#define MyAppVersion "1.9.34"

[Setup]
AppName=ClipDock
AppVersion={#MyAppVersion}
AppPublisher=ClipDock
AppPublisherURL=https://github.com/code-ing-m/ClipDock
DefaultDirName={autopf}\ClipDock
PrivilegesRequired=lowest
DefaultGroupName=ClipDock
AllowNoIcons=yes
OutputDir=..\dist
OutputBaseFilename=ClipDock_Setup
SetupIconFile=..\assets\icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\ClipDock.exe
UninstallDisplayName=ClipDock

[Languages]
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\ClipDock\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Dirs]
Name: "{reg:HKCU\Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders,My Video|{userdocs}\..\Videos}\ClipDock"

[Icons]
Name: "{group}\ClipDock"; Filename: "{app}\ClipDock.exe"
Name: "{autodesktop}\ClipDock"; Filename: "{app}\ClipDock.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\ClipDock.exe"; Description: "{cm:LaunchProgram,ClipDock}"; Flags: nowait postinstall skipifsilent
