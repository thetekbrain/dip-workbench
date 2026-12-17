"""Gespeicherte Arbeitsabläufe und ihre Vorschau."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Step:
    kind: str
    value: int | str | None

    def valid(self) -> bool:
        match self.kind, self.value:
            case "rating", int(stars):
                return 0 <= stars <= 5
            case "album", int(album):
                return album > 0
            case "tag", str(tag):
                return bool(tag.strip())
        return False


@dataclass(frozen=True)
class Effect:
    step: Step
    paths: tuple[str, ...]
    existing: int = 0


@dataclass(frozen=True)
class Preview:
    selected: int
    unavailable: int
    effects: tuple[Effect, ...]

    @property
    def paths(self) -> tuple[str, ...]:
        return tuple(dict.fromkeys(path for effect in self.effects
                                   if effect.step.kind != "rating" for path in effect.paths))
