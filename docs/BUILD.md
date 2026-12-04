# Build and verify RA2 1.006 Steam

Use native Windows, Python 3.10+ and a private build directory outside the source tree. Put these licensed inputs on local storage:

- VC6 RTM with VC98/BIN/CL.EXE, VC98/BIN/CVTRES.EXE, VC98/Include, VC98/ATL/Include, VC98/Lib, and COMMON/MSDEV98/BIN with MSPDB60.DLL and RC.EXE.
- The SP3 compiler directory containing the pinned C1.DLL, C1XX.DLL and C2.DLL under those names. See metadata/upstream/manifests/toolchain.json. Keep SP3 LINK 6.00.8447 separately. The PE identifies linker generation 6.0. The Rich product IDs alone do not identify the final linker service pack.
- The pinned UASM executable for the handwritten assembly inputs (digest in tools/game_build/retail_extras.py). Use the licensed SP3 LIB directory for the two pinned LIBCMT members.
- For static measurement, a local copy of the signed Steam GAME.EXE or the normalized unsigned reference. Default image generation consumes source, placement metadata and toolchain inputs. The original-resource build explicitly reads resource payloads from that local copy.

Run the following PowerShell from the repository root. Set these example paths to your own. The compiler and linker deliberately require new output directories.

```powershell
$kit = 'D:\private\vc6'
$sp3 = 'D:\private\vc6sp3'
$link = Join-Path $sp3 'LINK.EXE.sp3_8447'
$asm = 'D:\private\uasm64.exe'
$reference = 'D:\private\steam_game.exe'
$work = 'D:\builds\ra2-1006-replay'
$manifests = 'metadata/upstream/manifests'
$tools = 'tools/game_build'

foreach ($side in 'A','B') {
    $build = Join-Path $work "compile-$side"
    $image = Join-Path $work "own-$side"
    python -B "$tools/compile_units.py" --upstream src/upstream/meastes --overrides src/game --manifests $manifests --vc6 $kit --sp3 $sp3 --out $build --jobs 4
    if ($LASTEXITCODE) { throw "Compilation failed for $side" }
    python -B "$tools/verify_units.py" --objects "$build/obj" --manifests $manifests --target $reference --out "$work/matrix-$side"
    if ($LASTEXITCODE) { throw "Object verification failed for $side" }
    python -B "$tools/retail_link.py" --repo . --objects "$build/obj" --vc6 $kit --linker $link --uasm $asm --extra-library "$sp3/LIB" --res own --out $image --verify $reference
    if ($LASTEXITCODE) { throw "Link or placement verification failed for $side" }
}

python -B "$tools/verify_linked_functions.py" "$work/matrix-A/functions.tsv" $reference "$work/own-A/GAME.EXE" "$work/own-B/GAME.EXE" "$work/linked-functions.tsv"
python -B "$tools/verify_release.py" $reference "$work/own-A/GAME.EXE" "$work/own-B/GAME.EXE" --json "$work/repeat.json"
```

verify_release.py returns 1 if either complete image differs from the reference, including when both builds are reproducible. Its JSON reports the two results separately. The per-function verifier compares the exact body extent at each RVA and checks the reference digest for every row in the object matrix.

To measure the effect of the retail resources only:

```powershell
python -B "$tools/retail_link.py" --repo . --objects "$work/compile-A/obj" --vc6 $kit --linker $link --uasm $asm --extra-library "$sp3/LIB" --res original --resource-reference $reference --out "$work/original-A" --verify $reference
```

Each link retains private GAME.EXE, link-receipt.json, placement reports, the native linker map, native image and intermediate build products. Keep these private. For a build without target access, omit --verify and the two comparison commands and select own resources. The catalog allocates the retail extent for missing contributions; inventory the unclaimed intervals before interpreting a whole-file similarity count as source coverage. These images have been assessed statically.
 
## Checking the received source files

From the result directory run `python -B verify_delivery.py` before copying the verified tree to an empty build folder. SOURCE_FILES.json records each relative name and SHA-256. If a transfer client filtered hidden files, the verifier restores the checked gitignore.txt copy as tree/.gitignore. Missing or changed source files cause a nonzero exit and are listed by name.

## Checking resource equivalence

From the source root, run the following after the link. The verifier checks resource order, types, names, languages, leaf sizes and addresses. It compares all bytes of the section outside the permitted text and pixel ranges, including directory bytes and alignment padding.

```powershell
python -B "$tools/verify_resources.py" $reference "$work/own-A/GAME.EXE"
python -B "$tools/verify_resources.py" $reference "$work/original-A/GAME.EXE" --original
```
The native image step also requires the licensed VC98/BIN/REBASE.EXE from the VC6 kit.

The distribution step verifies all three complete function hashes before accepting each output body. Both resource modes include it. The checksum field preserves the signed edition value because the unsigned comparator removes the certificate and directory while retaining the stored field. Run `python -B tools/game_build/verify_signed_checksum.py <licensed-signed-exe>` to reproduce that relationship. The link receipt also reports the checksum computed over the unsigned build.

## Replaying the VC6 compiler view

Check the licensed kit before compilation. Use the same values for $kit, $sp3 and $asm as in the build example.

```powershell
python -B tools/game_build/verify_kit.py --vc6 $kit --sp3 $sp3 --uasm $asm --report "$work-kit.json"
if ($LASTEXITCODE) { throw 'Required kit files do not match' }
```

The distribution includes required-kit-sha256.txt with 1,042 expected file hashes, and MACHINE_INDEPENDENCE.md with the local failure diagnosis. A free R: drive is required during compilation. The compiler stages an LF snapshot and uses fixed relative include and source names. It checks the compiler and colocated MSPDB60.DLL with a single i386 smoke compile before starting the parallel units. Two independent builds may wait for each other while using R:. Choose two empty physical build paths at different depths when verifying another machine.

## Optional 1.001 assembly data input

To reproduce the closest image, add `--residual-source <path-to-retail_residual_data.asm>` to the retail_link.py invocation for either resource mode and use an empty output directory. Take `src/game/data/retail_residual_data.asm` from RobinDigitalPro/ra2-1001-decomp. The accepted SHA-256 after CRLF-to-LF normalization is `86eda3450ef474ac4965c325c11b2327b3272c2f748ec7c8232bafc305806ed0`. Omitting the option builds without this input. Both paths support reference-free own resources.
