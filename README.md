# Red Alert 2 1.006 Steam source reconstruction

This tree builds and measures reconstructed 32-bit Windows code against the unsigned Steam edition. The target has 4,485,392 bytes and SHA-256 `d30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30`. Two clean builds produced that exact unsigned image with the original resources. With the project resources, both builds differ at the same 15,484 byte positions, all confined to text and art payloads.

The starting point is the 1.006 reconstruction by meastes, including substantial contributions from mischa85. The pinned source export lives under `src/upstream/meastes`. Local source and replacement resources live under `src/game`. Build metadata identifies function extents and records provenance.

For prerequisites, commands and verification see [Build](docs/BUILD.md). For authorship and license information see [Sources and credits](docs/SOURCES_CREDITS.md) and [License](LICENSE.md).

The link receipt records the three distribution-adjusted function bodies and the signed edition checksum. The source verifier and static link comparison can run without launching the game.

## Reproducing the compiler environment

The build uses a fixed R: compiler view and verifies the selected VC6 components. Run the kit verifier and the native build commands in docs/BUILD.md. The distribution includes the expected hashes in required-kit-sha256.txt and the two-path experiment in MACHINE_INDEPENDENCE.md.

## Whole-image verification

| Resource mode | Size | Different byte positions | SHA-256 (both builds) |
| --- | ---: | ---: | --- |
| Original | 4,485,392 | 0 | `d30310a76307edcf79da1a57e239c6edd77ddf637a6a33e37592659add35ce30` |
| Own | 4,485,392 | 15,484 | `c8d02f48da85669b0a2f3fdbd27bf6f91535d0d2087dfb3c2cf73e62b86c6b25` |

The link includes 53 labelled 1.001 data declarations and six labelled 1.006 fallbacks. The latter preserve a GUID and five individual bytes whose original source names remain unknown. The original-resource build reads resource payloads from a privately supplied copy. Both modes use the same reconstructed code and data.
