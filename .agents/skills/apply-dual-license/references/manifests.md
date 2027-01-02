# Manifests and packages

For each kind of package, this page gives the license field that offers the choice, what it takes to
get both texts into the package, and how to check the result. Read the sections for the manifests
that the repository has.

In a license expression from the Software Package Data Exchange (SPDX), `OR` means that the user
chooses one license, and `AND` means that both apply at once. Use `MIT OR Apache-2.0` everywhere
that takes an expression. The order makes no difference.

Where a package also holds someone else's code, add its license with `AND`, and keep the choice in
parentheses, because `AND` binds more tightly than `OR`: `(MIT OR Apache-2.0) AND BSD-3-Clause`. Do
that even where the code is under one of the two, as in `(MIT OR Apache-2.0) AND MIT`, because
nobody can choose the other one for that code.

## Check a built package

A package manager decides for itself what goes into a package, and most of them don't look in the
repository's root. So build each package, and read what came out. In these commands, `<skill>`
stands for this skill's folder, and `$out` for a folder outside the repository:

```bash
out=$(mktemp -d)
```

| Package | Build it |
| --- | --- |
| Crate | `cargo package --workspace --no-verify --allow-dirty --target-dir "$out"`, which writes to `$out/package/`. Before version 1.90, Cargo can't package a crate that depends on another crate of the workspace that isn't published yet |
| npm | `npm pack --ignore-scripts --pack-destination "$out"`, in the package's folder. Leave out `--ignore-scripts` if the package's own `prepack` script puts files in place |
| Python | `uv build -o "$out"`, or `python3 -m build --outdir "$out"` |
| Gem | `gem build <name>.gemspec -o "$out/<name>.gem"` |
| NuGet | `dotnet pack -o "$out"` |

Then check what you built:

```bash
python3 <skill>/scripts/dual_license.py package "$out"/*.tgz
```

The script reads `.crate`, `.tgz`, `.whl`, `.tar.gz`, `.gem`, `.nupkg`, and `.jar` files. For each
package, it prints `ok` with the name of each license file, or `problem` for a text that isn't there
or was changed.

## Rust: `Cargo.toml`

```text
[workspace.package]
license = "MIT OR Apache-2.0"
```

- In a workspace, put the expression there once, and `license.workspace = true` in each crate. In a
  single crate, put `license` in `[package]`.
- Cargo's documentation calls `/` a deprecated way to write a choice, as in `MIT/Apache-2.0`. It
  keeps `license-file` for licenses that SPDX doesn't list.
- A crate's package holds only files from the crate's own folder, so copy both texts into the folder
  of each crate that is published.
- Where a crate has an `include` list, add `"LICENSE-*"` to it.
- To list a package's files without building it, run `cargo package --list -p <crate>`.

## JavaScript and TypeScript: `package.json`

```text
"license": "MIT OR Apache-2.0",
"files": ["dist", "LICENSE-*"]
```

- npm's documentation puts the expression in parentheses: `"(MIT OR Apache-2.0)"`. Both forms are
  valid, so leave the one that is there.
- npm always packs a file named `LICENSE` or `LICENCE`, with any extension, but not `LICENSE-MIT` or
  `LICENSE-APACHE`. Where `package.json` has a `files` list, those two are left out unless the list
  has them.
- In a workspace, each published package needs its own copies.
- To list a package's files without writing one, run `npm pack --dry-run --ignore-scripts`.

## Python: `pyproject.toml`

```text
[project]
license = "MIT OR Apache-2.0"
license-files = ["LICENSE-APACHE", "LICENSE-MIT"]
```

- Python Enhancement Proposal (PEP) 639 defines both fields. Remove the older forms: a table such as
  `license = {text = "MIT"}`, and the `License ::` classifiers, which a build tool may refuse next
  to an expression.
- The build tool has to support PEP 639. The first versions that do are hatchling 1.27.0, setuptools
  77.0.3, flit-core 3.12, pdm-backend 2.4.0, poetry-core 2.2.0, and uv-build 0.7.19. Raise the lower
  limit in `[build-system]` if it allows an older one, and follow `dependencies.md` for that change
  where it is adopted.
- Without `license-files`, some tools leave both texts out. A pattern that matches no file stops the
  build.
- In a wheel, the texts are in `<name>-<version>.dist-info/licenses/`.

## Go: `go.mod`

Go has no license field. The website for Go packages, pkg.go.dev, reads the files. It recognizes
`LICENSE-APACHE` and `LICENSE-MIT`, but not `LICENSE-APACHE.md` or `LICENSE.APACHE`. For a module in
a subfolder, the `go` command takes only a file named exactly `LICENSE` from the root, so put both
files in each module's folder.

## Ruby: `*.gemspec`

```text
spec.licenses = ["MIT", "Apache-2.0"]
spec.files = Dir["lib/**/*.rb"] + ["LICENSE-APACHE", "LICENSE-MIT"]
```

RubyGems takes a list of identifiers, and warns about an expression with `OR`. The list doesn't say
whether the user may choose, so the README has to. A gem holds only the files in `spec.files`.

## Java and Kotlin: `pom.xml` and Gradle

```text
<licenses>
  <license>
    <name>MIT</name>
    <url>https://opensource.org/license/mit</url>
    <distribution>repo</distribution>
  </license>
  <license>
    <name>Apache-2.0</name>
    <url>https://www.apache.org/licenses/LICENSE-2.0.txt</url>
    <distribution>repo</distribution>
  </license>
</licenses>
```

- Maven's documentation says that, with several licenses, the user may choose any of them. It
  recommends SPDX identifiers as names.
- In Gradle, add the same two with `licenses { license { … } }` in the publication's `pom { … }`.
- A JAR holds the texts only if the build copies them in. In Maven, add a `<resource>` that includes
  `LICENSE-*`, with the `<targetPath>` `META-INF`. In Gradle, use the `jar` task's `metaInf { … }`.
  Then check the sources JAR too, because it is a package of its own.

## .NET: `*.csproj`, or `Directory.Build.props` for all of them

```text
<PropertyGroup>
  <PackageLicenseExpression>MIT OR Apache-2.0</PackageLicenseExpression>
</PropertyGroup>
<ItemGroup>
  <None Include="LICENSE-APACHE;LICENSE-MIT" Pack="true" PackagePath="" />
</ItemGroup>
```

Use `PackageLicenseExpression` in place of `PackageLicenseFile`, because a package can't have both.
NuGet packs the two files only if an item says so.

## Dart and Flutter: `pubspec.yaml`

`pubspec.yaml` has no license field. The registry, pub.dev, and Flutter's license page read one
file, named exactly `LICENSE`. So a published package needs that file too, next to `LICENSE-APACHE`
and `LICENSE-MIT`. Flutter separates the parts with a line of 80 hyphens, and starts each part with
the package's name and a blank line:

```text
example_package

Copyright 2024 Example Corp.
Licensed under either the Apache License, Version 2.0, or the MIT License, at your option.
--------------------------------------------------------------------------------
example_package

<all of LICENSE-MIT>
--------------------------------------------------------------------------------
example_package

<all of LICENSE-APACHE>
```

With this file in the root, GitHub no longer names the two licenses on the repository's page. That
costs only the label. Tell the user.

## Other manifests

| Manifest | What to write | How the texts reach the user |
| --- | --- | --- |
| `composer.json` | `"license": ["MIT", "Apache-2.0"]`, which Composer reads as a choice, or `"(MIT or Apache-2.0)"` | In the archive of the repository. `git check-attr export-ignore LICENSE-MIT LICENSE-APACHE` prints `set` for a file that `.gitattributes` keeps out of it |
| `*.rockspec` (LuaRocks) | `license = "MIT OR Apache-2.0"` in `description` | In the source archive that `source.url` names |
| `Makefile.PL` (Perl) | `META_ADD => { 'meta-spec' => { version => 2 }, license => ['mit', 'apache_2_0'] }`. With `LICENSE => [ … ]`, MakeMaker 7.70 wrote `unknown` | List both files in `MANIFEST` |
| `Package.swift` | None | In the repository's root |
| `CITATION.cff` | A list under `license:` with `MIT` and `Apache-2.0`, which the format reads as a choice | — |
| A container image | `org.opencontainers.image.licenses="MIT OR Apache-2.0"`, if the image already has that label. It describes all the software in the image, so add the licenses of the rest with `AND` where you know them | Copy both files into the image |

For anything else, read the registry's documentation. If its license field takes an SPDX expression,
use the one above. If it takes a list, find out whether the list means a choice. If it takes only
one license, never name just one of the two: pick its entry for other licenses, and point to the
README's license section.
