from dip_workbench.volumes import locate, parse_mount

MOUNT = """/dev/disk3s1s1 on / (apfs, sealed, local, read-only, journaled)
map auto_home on /System/Volumes/Data/home (autofs, automounted, nobrowse)
/dev/disk9s1 on /Volumes/Meine Platte (2) (exfat, local, nodev)
//ich:geheim@NAS-1B8._smb._tcp.local/captures on /Volumes/captures (smbfs, nodev, nosuid, mounted by ich)
"""


def test_mac_volumes():
    mounts = parse_mount(MOUNT)
    assert mounts["/Volumes/Meine Platte (2)"] == ("exfat", "/dev/disk9s1")

    def find(path):
        v = locate(path, mounts, "Macintosh HD")
        return v.name, v.kind, v.server, v.connected
    assert find("/Users/a/Bilder") == ("Macintosh HD", "internal", "", True)
    assert find("/Volumes/Macintosh HD/Users") == ("Macintosh HD", "internal", "", True)
    assert find("/Volumes/Meine Platte (2)/x") == ("Meine Platte (2)", "external", "", True)
    assert find("/Volumes/captures") == ("captures", "network", "NAS-1B8", True)
    assert find("/Volumes/captures2/x") == ("captures2", "external", "", False)
    assert "geheim" not in locate("/Volumes/captures", mounts).description


def test_other_systems():
    mounts = {"C:\\": ("NTFS", "Windows"), "E:\\": ("exFAT", "Fotos"), "/mnt/nas": ("nfs4", "nas:/export")}
    assert locate("E:\\Urlaub", mounts).name == "Fotos (E:)"
    assert locate("C:\\Bilder", mounts).kind == "internal"
    assert not locate("F:\\x", mounts).connected
    assert locate("\\\\nas\\fotos\\x", mounts).kind == "network"
    assert locate("/mnt/nas/a", mounts).server == "nas"
    assert not locate("/run/media/ich/Stick/a", mounts).connected
    assert locate("/home/ich", mounts).kind == "internal"


def test_browsable_drives():
    from dip_workbench import volumes
    output = ("/dev/disk3s1s1 on / (apfs, sealed, local, read-only, journaled)\n"
              "/dev/disk3s6 on /System/Volumes/VM (apfs, local, noexec, nobrowse)\n"
              "/dev/disk3s3 on /Volumes/Recovery (apfs, local, journaled, nobrowse)\n"
              "/dev/disk5s1 on /Volumes/Fotos (alt) (exfat, local, nodev)\n"
              "//a@nas._smb._tcp.local/IT on /Volumes/IT (smbfs, nodev, nosuid, mounted by a)\n")
    hidden = volumes.parse_hidden(output)
    assert hidden == {"/System/Volumes/VM", "/Volumes/Recovery"}
    found = volumes.browsable(volumes.parse_mount(output), "Macintosh HD", hidden)
    assert [(v.mount, v.kind) for v in found] == [
        ("/", "internal"), ("/Volumes/Fotos (alt)", "external"), ("/Volumes/IT", "network")]
    assert [v.mount for v in volumes.browsable({}, "Mac")] == ["/"]
    windows = volumes.browsable({"C:\\": ("NTFS", "System"), "E:\\": ("exFAT", "Fotos")}, "PC")
    assert [v.mount for v in windows] == ["C:\\", "E:\\"]
