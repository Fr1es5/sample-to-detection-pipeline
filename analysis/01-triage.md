# Triage: XWORM Sample
Analysis I did through strings and file information. 

# Sample Selection
- **Source** : MalwareBazaar (link: (https://bazaar.abuse.ch/download/1a85d5d5d208e9d42d1bfac758a19c3846d72b70f370aba3b493f28a685dd6dd/))
- **Why this Sample**:
    - Well documented
    - .NET so decompilable into readable code
    - light (33 ko) with no known packer

# Identity 
File name: `1a85d5d5...dd6dd.exe`
Original File name: `XWormClient Goodluck.exe`
File type: PE32 executable (GUI) Intel 80386 Mono/.Net assembly, for MS Windows
Size of file: 33.0 KB 
Hashes :
    SHA256: `1a85d5d5d208e9d42d1bfac758a19c3846d72b70f370aba3b493f28a685dd6dd`
    MD5: `46d9c5d047ad389d53044ef53e0dd156`
    SHA1: `90ad4370b09bdb1121cd1aba72ad0fe1a99c8f18`
Compilation Timestamp: 2026-10-26 07:41:39 UTC (could have been forged) 
Virus Total infos:
    Family labels :`xworm`, `msil`, `asyncrat`
    Threat categories: trojan
    First seen in the wild: 2026-11-24 12:01:40 UTC
    Detection ratio: 55/65

# Structure
Packer: NETexecutableMicrosoft (from DIE)
Compiler: VB.NET
Language: VB.NET 
Library: .NET Framework 
PE structure:
    Sections:
        `.text`: entropy: 92.42%, Permissions: execute, virtual address (begin): `0x00002000`, virtual address (end): `0x000099B4`, Size: 33464 bytes
        .rsrc: 4.55`%
        .reloc: 1.52%
    Entrypoint: `0x000099AE` (section .text)
    Resources: 
        version
        manifest

# Strings of interest
    URLS: None 
    Domains: None 
    IP addresses: None 
    File paths:
        \drivers\etc\hosts
        \root\SecurityCenter2
        .ps1 powershell script file extension 
        .bat batch script file extension 
        \Software registry path fragment but usage to be determined 
    Registry keys: None 
    Mutex names: present but name likely in the encrypted config 
    Api names:
    Embedded Scripts/Commands:
        .ps1
        -ExecutionPolicy Bypass -File
        .bat
        @echo off
        timeout 3 > NUL
        DEL ... /f /q` 
        PCShutdown
        shutdown.exe /f /s /t 0
        PCRestart
        shutdown.exe /f /r /t 0
        PCLogoff
        shutdown.exe -L
        RunShell
        StartDDos
        StopDDos
        RemovePlugins
        uninstall
        update 
        powershell.exe -ExecutionPolicy Bypass Add-MpPreference -ExclusionPath ' and -ExclusionProcess '
    Status Messages:
        Plugins Removed!
        Plugin Error!
        Modified successfully!
        HostsMSG
        HostsErr
        Err HWID
        OfflineKeylogger Not Enabled
    Encoded Strings:
    ```
    ksshE7yCpYFX5sp1hHPWdA==
    OcMHHmJiaimoQKLdGA2XWA==
    mgScpUrTI8U65jsSKK/AEEgbWPZRYgxiVzDF1ViQVSo=
    vum6UtDYV/iLlinbNPgpCw==
    xeQEWpCGzSKNOvtY8B15kg==
    2hVdxqv86tJTI7gZZjTLvQ==
    nnjHIsA0ns7ywN4B
    ```
    Hints for networking:
        Content-Type: application/x-www-form-urlencoded 
        POST / HTTP/1.1
        ClientSocket
        System.Net 
        IpAddress 
        GetHostAddresses 
        Content-length: 5235 
        Ping! pong 
        Close 
        Xchat (?)
    Hints for Process injection:
        injRun
        Invoke 
    Hints for creds access:
        OfflineKeylogger Not enabled

# Capabilities (using CAPA)
**Att&ck Tactic : att&ck technique** 
    Collection: Archive Collected Data [T1560]
    Collection: Screen Capture 
    Defense Evasion: Deobfuscate/Decode files or informations [T1140]
    Defense Evasion: Indicator Removal:: File Deletion [T1070]
    Defense Evasion: Obfuscated file or information [T1027]
    Discovery: Account Discovery [T1087]
    Discovery: File and directory Discovery [T1083] 
    Discovery: System information Discovery [T1082]
    Discovery: System ownser/user Discovery [T1033]
    Discovery: Process discovery [T1057]
    Execution: Windows Management instrumentation [T1047]

**MBC objecctive : MBC Behavior**
    Command and control : C2 communication:: Receive and send Data
    Communication: Dns Communication:: Resolve
    Communication: HTTP Communication:: Create Request / Download URL / Send Request 
    Communication: Socket communication:: Create TCP socket / receive data / send data
    Cryptography: Cryptographic Hash:: MD5
    Data: Decode and encode data::  Base64 
    File System: Read and Write file
    Operating System: Registry:: Delete Registry Key/ Query Registry Value/ Set Registry Key 
    Process: Create Mutex/ Create Process/ Create Thread/ Suspend Thread/ Terminate Process 

**Capabilities**:
    self delete (2 matches)
    save image in .NET
    reference WMI statements
    capture screenshot
    send data (3 matches)
    receive and write data from server to client
    resolve DNS
    reference HTTP User-Agent string
    send HTTP request with Host header
    set HTTP User-Agent in .NET
    create HTTP request
    compress data using GZip in .NET (2 matches)
    decode data using Base64 in .NET (3 matches)
    encode data using Base64
    hash data with MD5 (4 matches)
    generate random numbers in .NET (6 matches)
    generate random filename in .NET
    get common file path (2 matches)
    check if file exists
    read file in .NET
    write file in .NET (3 matches)
    get graphical window text
    get number of processors
    get disk size
    manipulate unmanaged memory in .NET
    create or open mutex on Windows
    get hostname (2 matches)
    get OS version in .NET (2 matches)
    get process image filename
    create a process with modified I/0 handles and window (3 matches)
    create process in .NET (7 matches)
    enumerate processes
    terminate process (4 matches)
    query or enumerate registry value
    set registry value
    delete registry key
    get session integrity level
    get session user name (3 matches)
    create thread (3 matches)
    suspend thread (7 matches)
    execute via timer in .NET
    access WMI data in .NET (2 matches)
    get .NET assembly entry point
    invoke .NET assembly method
    load .NET assembly (2 matches)
    unmanaged call (5 matches)
    compiled to the .NET platform

# Hypotheses:
- The base64 blobs are the encrypted config (C2, port, mutex) | Find the decryption routine and key in dnSpy, decrypt the values 
- The sample connects to a C2 over a raw TCP socket | Wireshark and INetSim logs show a connection attempt and DNS lookup 
- It receives a command set from the C2 (`RunShell`, `StartDDos`, ...) | Decompile the command handler 
- It runs PowerShell to add Defender exclusions | Sysmon event ID 1 shows `powershell.exe` with `Add-MpPreference` 
- It persists through the registry | Procmon and Regshot show a Run key or similar write
- It deletes itself using a batch file | Procmon shows `.bat` creation and file deletion
- It modifies the hosts file | Procmon shows writes to `\drivers\etc\hosts` 
- It queries installed antivirus via WMI | Decompile the `SecurityCenter2` query
- It loads plugins or .NET assemblies sent by the C2 | Decompile the assembly loading code
- It includes an offline keylogger | Decompile the keylogger code, check for log files 

# Open questions
- Which path and process name are passed to the Defender exclusion?
- What is the mutex name, and where is it generated?
- Does the sample behave differently without a real C2 (INetSim only)?
- Which of the three network hints (HTTP POST, raw socket, DNS) is the
  actual C2 channel?

