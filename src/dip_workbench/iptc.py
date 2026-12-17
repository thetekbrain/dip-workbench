"""IPTC Photo Metadata 2025.1, Feldzuordnungen nach IPTC (CC BY 4.0).
https://iptc.org/std/photometadata/specification/iptc-pmd-techreference_2025.1.json
https://creativecommons.org/licenses/by/4.0/ – gekürzt, übersetzt und um RDF-Typen ergänzt.
"""

import json
from typing import NamedTuple


class Field(NamedTuple):
    label: str
    tag: str
    kind: str = "text"
    array: str = ""
    iim: int = 0


CORE = {
    "altTextAccessibility": Field("Alternativtext", "Iptc4xmpCore:AltTextAccessibility", "AltLang"),
    "cityName": Field("Stadt", "photoshop:City", "text", "", 90),
    "copyright": Field("Copyright", "dc:rights", "AltLang", "", 116),
    "countryName": Field("Land", "photoshop:Country", "text", "", 101),
    "countryCode": Field("Ländercode", "Iptc4xmpCore:CountryCode", "text", "", 100),
    "creator": Field("Ersteller", "dc:creator", "text", "Seq", 80),
    "creatorContactInfo": Field("Kontaktdaten", "Iptc4xmpCore:CreatorContactInfo", "CreatorContactInfo"),
    "jobtitle": Field("Berufsbezeichnung", "photoshop:AuthorsPosition", "text", "", 85),
    "creditLine": Field("Bildnachweis", "photoshop:Credit", "text", "", 110),
    "dateCreated": Field("Erstellungsdatum", "photoshop:DateCreated", "date-time", "", 55),
    "description": Field("Beschreibung", "dc:description", "AltLang", "", 120),
    "captionWriter": Field("Verfasser der Beschreibung", "photoshop:CaptionWriter", "text", "", 122),
    "extDescrAccessibility": Field("Ausführlicher Alternativtext", "Iptc4xmpCore:ExtDescrAccessibility", "AltLang"),
    "headline": Field("Überschrift", "photoshop:Headline", "text", "", 105),
    "instructions": Field("Anweisungen", "photoshop:Instructions", "text", "", 40),
    "intellectualGenre": Field("Redaktionelles Genre", "Iptc4xmpCore:IntellectualGenre", "text", "", 4),
    "jobid": Field("Auftragsnummer", "photoshop:TransmissionReference", "text", "", 103),
    "provinceState": Field("Bundesland", "photoshop:State", "text", "", 95),
    "usageTerms": Field("Nutzungsbedingungen", "xmpRights:UsageTerms", "AltLang"),
    "sceneCodes": Field("Szenencodes", "Iptc4xmpCore:Scene", "text", "Bag"),
    "source": Field("Quelle", "photoshop:Source", "text", "", 115),
    "subjectCodes": Field("Themencodes", "Iptc4xmpCore:SubjectCode", "text", "Bag", 12),
    "sublocationName": Field("Ortsteil", "Iptc4xmpCore:Location", "text", "", 92),
    "title": Field("Titel", "dc:title", "AltLang", "", 5),
}

EXTENSION = {
    "additionalModelInfo": Field("Weitere Modellangaben", "Iptc4xmpExt:AddlModelInfo"),
    "aIPromptInformation": Field("KI-Prompt", "Iptc4xmpExt:AIPromptInformation"),
    "aiPromptWriterName": Field("Verfasser des KI-Prompts", "Iptc4xmpExt:AIPromptWriterName"),
    "aISystemUsed": Field("KI-System", "Iptc4xmpExt:AISystemUsed"),
    "aISystemVersionUsed": Field("KI-Version", "Iptc4xmpExt:AISystemVersionUsed"),
    "artworkOrObjects": Field("Kunstwerke und Objekte", "Iptc4xmpExt:ArtworkOrObject", "ArtworkOrObject", "Bag"),
    "organisationInImageCodes": Field("Organisationscodes", "Iptc4xmpExt:OrganisationInImageCode", "text", "Bag"),
    "contributors": Field("Mitwirkende", "Iptc4xmpExt:Contributor", "EntityWRole", "Bag"),
    "copyrightOwners": Field("Rechteinhaber", "plus:CopyrightOwner", "CopyrightOwner", "Seq"),
    "aboutCvTerms": Field("Themenbegriffe", "Iptc4xmpExt:AboutCvTerm", "CvTerm", "Bag"),
    "dataMining": Field("Data Mining", "plus:DataMining", "uri"),
    "digitalImageGuid": Field("Bild-GUID", "Iptc4xmpExt:DigImageGUID"),
    "digitalSourceType": Field("Digitale Quellenart", "Iptc4xmpExt:DigitalSourceType", "uri"),
    "embdEncRightsExprs": Field("Eingebettete Rechteangaben", "Iptc4xmpExt:EmbdEncRightsExpr", "EmbdEncRightsExpr", "Bag"),
    "eventId": Field("Ereignis-IDs", "Iptc4xmpExt:EventId", "uri", "Bag"),
    "event": Field("Anlass", "Iptc4xmpExt:Event", "AltLang"),
    "genres": Field("Genres", "Iptc4xmpExt:Genre", "CvTerm", "Bag"),
    "imageCreators": Field("Bildersteller", "plus:ImageCreator", "ImageCreator", "Seq"),
    "imageRating": Field("IPTC-Bewertung", "xmp:Rating"),
    "imageRegion": Field("Bildregionen", "Iptc4xmpExt:ImageRegion", "ImageRegion", "Bag"),
    "registryEntries": Field("Registrierungen", "Iptc4xmpExt:RegistryId", "RegistryEntry", "Bag"),
    "suppliers": Field("Bildlieferanten", "plus:ImageSupplier", "ImageSupplier", "Seq"),
    "imageSupplierImageId": Field("Bild-ID des Lieferanten", "plus:ImageSupplierImageID"),
    "licensors": Field("Lizenzgeber", "plus:Licensor", "Licensor", "Seq"),
    "linkedEncRightsExprs": Field("Verlinkte Rechteangaben", "Iptc4xmpExt:LinkedEncRightsExpr", "LinkedEncRightsExpr", "Bag"),
    "locationCreated": Field("Aufnahmeort", "Iptc4xmpExt:LocationCreated", "Location", "Bag"),
    "locationsShown": Field("Abgebildete Orte", "Iptc4xmpExt:LocationShown", "Location", "Bag"),
    "maxAvailHeight": Field("Maximale Höhe", "Iptc4xmpExt:MaxAvailHeight", "integer"),
    "maxAvailWidth": Field("Maximale Breite", "Iptc4xmpExt:MaxAvailWidth", "integer"),
    "minorModelAgeDisclosure": Field("Altersangabe Minderjähriger", "plus:MinorModelAgeDisclosure", "uri"),
    "modelAges": Field("Alter der Modelle", "Iptc4xmpExt:ModelAge", "integer", "Bag"),
    "modelReleaseDocuments": Field("Modellfreigaben (IDs)", "plus:ModelReleaseID", "text", "Bag"),
    "modelReleaseStatus": Field("Status der Modellfreigabe", "plus:ModelReleaseStatus", "uri"),
    "organisationInImageNames": Field("Abgebildete Organisationen", "Iptc4xmpExt:OrganisationInImageName", "text", "Bag"),
    "otherConstraints": Field("Weitere Einschränkungen", "plus:OtherConstraints", "AltLang"),
    "personInImageNames": Field("Abgebildete Personen", "Iptc4xmpExt:PersonInImage", "text", "Bag"),
    "personsShown": Field("Personendetails", "Iptc4xmpExt:PersonInImageWDetails", "PersonWDetails", "Bag"),
    "productsShown": Field("Abgebildete Produkte", "Iptc4xmpExt:ProductInImage", "ProductWGtin", "Bag"),
    "propertyReleaseDocuments": Field("Objektfreigaben (IDs)", "plus:PropertyReleaseID", "text", "Bag"),
    "propertyReleaseStatus": Field("Status der Objektfreigabe", "plus:PropertyReleaseStatus", "uri"),
    "webstatementRights": Field("Rechte im Web", "xmpRights:WebStatement", "uri"),
}

STRUCTURES = {
    "CreatorContactInfo": {
        "address": Field("Straße", "Iptc4xmpCore:CiAdrExtadr"),
        "city": Field("Stadt", "Iptc4xmpCore:CiAdrCity"),
        "country": Field("Land", "Iptc4xmpCore:CiAdrCtry"),
        "emailwork": Field("E-Mail", "Iptc4xmpCore:CiEmailWork"),
        "phonework": Field("Telefon", "Iptc4xmpCore:CiTelWork"),
        "postalCode": Field("Postleitzahl", "Iptc4xmpCore:CiAdrPcode"),
        "region": Field("Region", "Iptc4xmpCore:CiAdrRegion"),
        "weburlwork": Field("Webseite", "Iptc4xmpCore:CiUrlWork", "url"),
    },
    "ArtworkOrObject": {
        "circaDateCreated": Field("Ungefähres Datum", "Iptc4xmpExt:AOCircaDateCreated"),
        "contentDescription": Field("Inhalt", "Iptc4xmpExt:AOContentDescription", "AltLang"),
        "contributionDescription": Field("Beitrag", "Iptc4xmpExt:AOContributionDescription", "AltLang"),
        "copyright": Field("Copyright", "Iptc4xmpExt:AOCopyrightNotice"),
        "creator": Field("Ersteller", "Iptc4xmpExt:AOCreator", "text", "Seq"),
        "creatorIdentifiers": Field("Ersteller-IDs", "Iptc4xmpExt:AOCreatorId", "uri", "Bag"),
        "currentCopyrightOwnerIdentifier": Field("Rechteinhaber-ID", "Iptc4xmpExt:AOCurrentCopyrightOwnerId", "uri"),
        "currentCopyrightOwnerName": Field("Rechteinhaber", "Iptc4xmpExt:AOCurrentCopyrightOwnerName"),
        "currentLicensorIdentifier": Field("Lizenzgeber-ID", "Iptc4xmpExt:AOCurrentLicensorId", "uri"),
        "currentLicensorName": Field("Lizenzgeber", "Iptc4xmpExt:AOCurrentLicensorName"),
        "dateCreated": Field("Erstellungsdatum", "Iptc4xmpExt:AODateCreated", "date-time"),
        "physicalDescription": Field("Material und Maße", "Iptc4xmpExt:AOPhysicalDescription", "AltLang"),
        "source": Field("Quelle", "Iptc4xmpExt:AOSource"),
        "sourceInventoryNr": Field("Inventarnummer", "Iptc4xmpExt:AOSourceInvNo"),
        "sourceInventoryUrl": Field("Inventarlink", "Iptc4xmpExt:AOSourceInvURL", "url"),
        "stylePeriod": Field("Stilepoche", "Iptc4xmpExt:AOStylePeriod", "text", "Bag"),
        "title": Field("Titel", "Iptc4xmpExt:AOTitle", "AltLang"),
    },
    "CvTerm": {
        "cvId": Field("Vokabular-ID", "Iptc4xmpExt:CvId", "uri"),
        "cvTermId": Field("Begriffs-ID", "Iptc4xmpExt:CvTermId", "uri"),
        "cvTermName": Field("Begriff", "Iptc4xmpExt:CvTermName", "AltLang"),
        "cvTermRefinedAbout": Field("Präzisierung", "Iptc4xmpExt:CvTermRefinedAbout", "uri"),
    },
    "EmbdEncRightsExpr": {
        "encRightsExpr": Field("Rechteausdruck", "Iptc4xmpExt:EncRightsExpr"),
        "rightsExprEncType": Field("Kodierung", "Iptc4xmpExt:RightsExprEncType"),
        "rightsExprLangId": Field("Rechtesprache", "Iptc4xmpExt:RightsExprLangId", "uri"),
    },
    "Entity": {
        "identifiers": Field("Kennungen", "xmp:Identifier", "uri", "Bag"),
        "name": Field("Name", "Iptc4xmpExt:Name", "AltLang"),
    },
    "EntityWRole": {
        "identifiers": Field("Kennungen", "xmp:Identifier", "uri", "Bag"),
        "name": Field("Name", "Iptc4xmpExt:Name", "AltLang"),
        "role": Field("Rollen", "Iptc4xmpExt:Role", "text", "Bag"),
    },
    "ImageRegion": {
        "regionBoundary": Field("Umriss", "Iptc4xmpExt:RegionBoundary", "RegionBoundary"),
        "rId": Field("Regions-ID", "Iptc4xmpExt:rId"),
        "name": Field("Name", "Iptc4xmpExt:Name", "AltLang"),
        "rCtype": Field("Inhaltstypen", "Iptc4xmpExt:rCtype", "Entity", "Bag"),
        "rRole": Field("Funktionen", "Iptc4xmpExt:rRole", "Entity", "Bag"),
    },
    "RegionBoundary": {
        "rbShape": Field("Form", "Iptc4xmpExt:rbShape"),
        "rbUnit": Field("Einheit", "Iptc4xmpExt:rbUnit"),
        "rbX": Field("X", "Iptc4xmpExt:rbX"),
        "rbY": Field("Y", "Iptc4xmpExt:rbY"),
        "rbW": Field("Breite", "Iptc4xmpExt:rbW"),
        "rbH": Field("Höhe", "Iptc4xmpExt:rbH"),
        "rbRx": Field("Radius", "Iptc4xmpExt:rbRx"),
        "rbVertices": Field("Eckpunkte", "Iptc4xmpExt:rbVertices", "RegionBoundaryPoint", "Seq"),
    },
    "RegionBoundaryPoint": {
        "rbX": Field("X", "Iptc4xmpExt:rbX"),
        "rbY": Field("Y", "Iptc4xmpExt:rbY"),
    },
    "LinkedEncRightsExpr": {
        "linkedRightsExpr": Field("Link", "Iptc4xmpExt:LinkedRightsExpr", "url"),
        "rightsExprEncType": Field("Kodierung", "Iptc4xmpExt:RightsExprEncType", "uri"),
        "rightsExprLangId": Field("Rechtesprache", "Iptc4xmpExt:RightsExprLangId", "uri"),
    },
    "Location": {
        "city": Field("Stadt", "Iptc4xmpExt:City"),
        "countryCode": Field("Ländercode", "Iptc4xmpExt:CountryCode"),
        "countryName": Field("Land", "Iptc4xmpExt:CountryName"),
        "gpsAltitude": Field("GPS-Höhe", "exif:GPSAltitude"),
        "gpsAltitudeRef": Field("Höhenbezug", "exif:GPSAltitudeRef"),
        "gpsLatitude": Field("Breitengrad", "exif:GPSLatitude"),
        "gpsLongitude": Field("Längengrad", "exif:GPSLongitude"),
        "identifiers": Field("Orts-IDs", "Iptc4xmpExt:LocationId", "uri", "Bag"),
        "name": Field("Ortsname", "Iptc4xmpExt:LocationName", "AltLang"),
        "provinceState": Field("Bundesland", "Iptc4xmpExt:ProvinceState"),
        "sublocation": Field("Ortsteil", "Iptc4xmpExt:Sublocation"),
        "worldRegion": Field("Weltregion", "Iptc4xmpExt:WorldRegion"),
    },
    "PersonWDetails": {
        "characteristics": Field("Merkmale", "Iptc4xmpExt:PersonCharacteristic", "CvTerm", "Bag"),
        "description": Field("Beschreibung", "Iptc4xmpExt:PersonDescription", "AltLang"),
        "identifiers": Field("Personen-IDs", "Iptc4xmpExt:PersonId", "uri", "Bag"),
        "name": Field("Name", "Iptc4xmpExt:PersonName", "AltLang"),
    },
    "ProductWGtin": {
        "description": Field("Beschreibung", "Iptc4xmpExt:ProductDescription", "AltLang"),
        "gtin": Field("GTIN", "Iptc4xmpExt:ProductGTIN"),
        "identifiers": Field("Produkt-ID", "Iptc4xmpExt:ProductId", "uri", "Bag"),
        "name": Field("Name", "Iptc4xmpExt:ProductName", "AltLang"),
    },
    "RegistryEntry": {
        "assetIdentifier": Field("Eintrags-ID", "Iptc4xmpExt:RegItemId"),
        "registryIdentifier": Field("Register-ID", "Iptc4xmpExt:RegOrgId"),
        "role": Field("Registerrolle", "Iptc4xmpExt:RegEntryRole", "uri"),
    },
    "Licensor": {
        "licensorId": Field("Lizenzgeber-ID", "plus:LicensorID"),
        "licensorName": Field("Lizenzgeber", "plus:LicensorName"),
        "licensorAddress": Field("Straße", "plus:LicensorStreetAddress"),
        "licensorAddressDetail": Field("Adresszusatz", "plus:LicensorExtendedAddress"),
        "licensorCity": Field("Stadt", "plus:LicensorCity"),
        "licensorStateProvince": Field("Region", "plus:LicensorRegion"),
        "licensorPostalCode": Field("Postleitzahl", "plus:LicensorPostalCode"),
        "licensorCountryName": Field("Land", "plus:LicensorCountry"),
        "licensorTelephoneType1": Field("Telefonart 1", "plus:LicensorTelephoneType1", "url"),
        "licensorTelephone1": Field("Telefon 1", "plus:LicensorTelephone1"),
        "licensorTelephoneType2": Field("Telefonart 2", "plus:LicensorTelephoneType2", "url"),
        "licensorTelephone2": Field("Telefon 2", "plus:LicensorTelephone2"),
        "licensorEmail": Field("E-Mail", "plus:LicensorEmail"),
        "licensorUrl": Field("Webseite", "plus:LicensorURL", "url"),
    },
    "CopyrightOwner": {
        "copyrightOwnerId": Field("Rechteinhaber-ID", "plus:CopyrightOwnerID"),
        "copyrightOwnerName": Field("Rechteinhaber", "plus:CopyrightOwnerName"),
    },
    "ImageCreator": {
        "imageCreatorId": Field("Ersteller-ID", "plus:ImageCreatorID"),
        "imageCreatorName": Field("Ersteller", "plus:ImageCreatorName"),
    },
    "ImageSupplier": {
        "imageSupplierId": Field("Lieferanten-ID", "plus:ImageSupplierID"),
        "imageSupplierName": Field("Bildlieferant", "plus:ImageSupplierName"),
    },
}

FIELDS = CORE | EXTENSION


def contents_text(key: str, value: str) -> str:
    """Für Suche und Rückfragen nur die Inhalte zeigen, ohne die internen Feldnamen."""
    def contents(records):
        for record in records:
            for item in record.values():
                if isinstance(item, list):
                    yield from contents(item)
                else:
                    yield item

    if value and key in FIELDS and FIELDS[key].kind in STRUCTURES:
        value = ", ".join(contents(json.loads(value)))
    return value


def text_example(key: str, value: str) -> str:
    value = contents_text(key, value)
    return value if len(value) <= 120 else value[:120] + "…"
