Option Explicit

Dim files, shell, folder, pythonw, previousPath
Set files = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
folder = files.GetParentFolderName(WScript.ScriptFullName)
pythonw = files.BuildPath(folder, ".venv\Scripts\pythonw.exe")

If Not files.FileExists(pythonw) Then
    MsgBox "Run setup-windows.cmd first, then open Deektator again.", vbExclamation, "Deektator"
    WScript.Quit 1
End If

shell.CurrentDirectory = folder
previousPath = shell.Environment("Process")("PYTHONPATH")
If Len(previousPath) > 0 Then
    shell.Environment("Process")("PYTHONPATH") = folder & ";" & previousPath
Else
    shell.Environment("Process")("PYTHONPATH") = folder
End If
shell.Run Chr(34) & pythonw & Chr(34) & " -P -m deektator", 0, False
