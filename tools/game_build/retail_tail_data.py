"""Place the six labelled 1.006 fallback initializers in their retail slots."""
import re


PLACEMENTS = (
    ("_DSurfaceBracketByte", 0x3A0BC9, 1),
    ("_AfterInfantryControlsByte", 0x3A350C, 1),
    ("_BeforeRadarEventTypesByte", 0x3A8D50, 1),
    ("_AfterTabBarHeightByte", 0x3ADD88, 1),
    ("_BetweenD3DCallbackGuids", 0x3AFFC0, 16),
    ("_BeforeFirewallDeltaByte", 0x3E63D8, 1),
)


def contributions(repo):
    source = repo / "src/game/data/retail_residual_data_1006.asm"
    text = source.read_text(encoding="ascii")
    public = re.findall(r"^PUBLIC (\w+)$", text, re.MULTILINE)
    declarations = re.findall(r"^(\w+) db (.+)$", text, re.MULTILINE)
    expected = [name for name, _, _ in PLACEMENTS]
    if public != expected or [name for name, _ in declarations] != expected:
        raise ValueError(f"{source.name}: missing, reordered or duplicate DB label")
    for (name, rva, size), (_, operands) in zip(PLACEMENTS, declarations):
        words = [word.strip() for word in operands.split(",")]
        if len(words) != size or any(not re.fullmatch(r"[0-9][0-9A-Fa-f]{0,2}h", w) for w in words):
            raise ValueError(f"{source.name}: invalid DB operands for {name}")
        data = bytes(int(word[:-1], 16) for word in words)
        yield rva, data, "1.006 labelled data fallback"
