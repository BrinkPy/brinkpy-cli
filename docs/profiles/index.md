---
description: "How to create, edit, view, validate, copy, rename, and delete Brinkpy profiles, the YAML files in your project folder that hold the run options."
---

# Profile Management

Profiles are YAML configuration files that control run options for analysis, design, and simulation. The `default` profile is built-in and cannot be modified.

Each profile you create is saved as `profiles/<name>.yaml` in your project folder. You can manage profiles with the commands on this page, or open and edit the YAML files directly in your IDE.

For detailed documentation of all available profile options, see the [Profile Options Reference](profile-reference.md).

## Typical Workflow

1. Create a profile with default settings:

    ```bash
    brinkpy profile new myprofile
    ```

2. Edit `profiles/myprofile.yaml` in your IDE, or in a terminal text editor (see [Editing Profiles](#editing-profiles)).

3. Check the profile for errors:

    ```bash
    brinkpy profile validate myprofile
    ```

4. Use the profile in a run:

    ```bash
    brinkpy analyze myprofile
    ```

## Creating a New Profile

Create a profile with default settings, saved as `profiles/<name>.yaml`.

Usage: `brinkpy profile new <name> [--description "Description"] [--force]`

Alias: `brinkpy profile create <name>`

- `--description`, `-d`: A short description stored in the profile (default: `User-defined profile`)
- `--force`, `-f`: Overwrite the profile if one with the same name already exists

Example:

```bash
brinkpy profile new custom --description "My custom profile"
```

## Editing Profiles

Open a profile in a terminal text editor.

Usage: `brinkpy profile nano <name>` or `brinkpy profile vim <name>`

Alias: `brinkpy profile vi <name>` (for vim)

These commands require nano or vim to be installed. They are usually available on macOS and Linux but not on Windows, where editing the YAML file in your IDE is the practical choice.

## Viewing Profiles

Display a profile's contents.

Usage: `brinkpy profile show <name> [--raw]`

Alias: `brinkpy profile echo <name>`

- Without options: A formatted view of every option a run uses, including the defaults of options the profile leaves out, with the values that differ from the defaults highlighted
- `--raw`, `-r`: The YAML file as written, including your comments

## Listing All Profiles

List the built-in `default` profile and every profile in your project folder, with their descriptions.

Usage: `brinkpy profile list`

Alias: `brinkpy profile ls`

## Validating Profiles

Check a profile for errors. Validation checks that every section and option name is recognized and that each value has the expected type and is within its limits. Every run also validates its profile before it starts, so this command is a way to catch errors early.

Usage: `brinkpy profile validate <name>`

Alias: `brinkpy profile val <name>`

## Copying Profiles

Copy an existing profile to a new name.

Usage: `brinkpy profile copy <source> <destination> [--validate]`

Alias: `brinkpy profile cp <source> <destination>`

- `--validate`, `-v`: Validate the source profile before copying

Example:

```bash
brinkpy profile copy myprofile myprofile2
```

## Renaming Profiles

Rename a profile.

Usage: `brinkpy profile rename <old_name> <new_name> [--validate]`

Alias: `brinkpy profile mv <old_name> <new_name>`

- `--validate`, `-v`: Validate the profile before renaming

## Deleting Profiles

Delete a profile. Brinkpy asks you to confirm first.

Usage: `brinkpy profile delete <name>`

Aliases: `brinkpy profile del <name>`, `brinkpy profile rm <name>`

!!! note "The default profile"
    The `default` profile is reserved: you cannot delete or rename it, or use `default` as the name of another profile.
