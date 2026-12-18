# Quick Marks for Revit 2026

Renumber equipment in the order you click it. Quick Marks writes to the **Identity Mark** custom instance text parameter. Existing tags that display this parameter update with the equipment.

For example, pick six unit heaters, enter `UH-TI-` as the prefix and `1` as the starting number, and preview `UH-TI-1` through `UH-TI-6`. Enter `01` to keep a leading zero.

## Install

Use Revit 2026 with a compatible version of pyRevit and its IronPython engine.

1. [Download the project ZIP](https://github.com/itsanicode/Element-Rename-and-Renumber/archive/refs/heads/main.zip) and choose **Extract All**.
2. Open [Install-QuickMarks-v2.ps1](Install-QuickMarks-v2.ps1) in Windows PowerShell ISE, review it, then press **F5** to run the entire script.
3. In Revit, select **pyRevit → Reload**. Look for **Quick Marks → Numbering → Renumber Marks**.

The installer checks the packaged files and installs them under `%APPDATA%\pyRevit\Extensions\QuickMarks.extension`. It moves a previous installation to `%APPDATA%\pyRevit\QuickMarks-Backups` before replacing it.

For manual installation, copy the [QuickMarks.extension](QuickMarks.extension) folder into `%APPDATA%\pyRevit\Extensions` and reload pyRevit. If the tab is missing, add the parent **Extensions** folder under **pyRevit → Settings → Custom Extension Directories**.

## Renumber equipment

1. Start **Renumber Marks** and click the equipment instances in the desired order. Repeated clicks count once.
2. Press **Esc** to preview the list. Check each element ID and current mark, then edit **Prefix** and **Start at**. Include any separator in the prefix.
3. Choose **Apply marks** to save the batch or **Cancel** to leave the model unchanged. One Revit Undo reverses the batch.

Open [QuickStart.html](QuickStart.html) locally for an interactive six-heater example.

## Scope and checks

- The command leaves the built-in Mark and type parameters unchanged. It does not place new tags.
- Each pick needs one writable custom instance text parameter named exactly `Identity Mark`. The tool skips incompatible picks and explains why.
- Check your numbering range before applying. The tool does not check for matching marks elsewhere in the model.
- The Python tests simulate the Revit API. Before production use, try two elements in a project copy, confirm their tag labels update, then verify Undo. Live Revit 2026 and Windows PowerShell ISE testing is pending.

## Run the tests

From the repository root in PowerShell with Python 3 installed, run

```powershell
$env:PYTHONPATH = 'QuickMarks.extension/lib'
python -m unittest discover -s tests -v
```

The self-contained installer embeds the extension files and guide. The package test checks that these match the source in this repository.
