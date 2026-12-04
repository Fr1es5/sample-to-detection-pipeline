### File structure after dnspy decompilation:

|Namespace|Classes|
|---------|-------|
| - | Module, Settings |
| My | MyApplication, MyComputer, MyProject|
| Stub | AlgorithmAES, ClientSocket, Helper, Main, Messages, Uninstaller|

### Entrypoint: 
Stub.Stub.Main 

Classes and method names are readable 

### Overview of what the sample is doing
Decrypts base64 Strings --> Creates Mutex --> Applies Defender exclusion trhough shell --> Prevents computer from turning off due to inactivity --> establishes a connection with a C2 host after decryption of encrypted blobs -->  Sends encrypted computer info to server -->  server replies back with some info --> depends on info malware executes code on the infected machine 

Mutex creation: creates a mutex with the name `nnjHIsA0ns7ywN4B` 

Anti-Analysis checks: MyProject class in My namespace hides itself when a debugger is present. Main malware activity has no VM, debugger or sandboxing checks. 

### Config decryption 
`Settings` class had the base64 strings found via FLOSS previously and `Main` class decrypts them at the start of the malware program
Decryption Method: AlgorithmAES.Decrypt
Encryption alogrithm: AES-256-ECB 
Key used: the MD5 hash of the `Mutex` name copied twice, with the last byte of the first copy overlapped by the first byte of the second copy
`db95c291eb41ae99edc843ac9d2765db95c291eb41ae99edc843ac9d2765ee00` 

|Settings class Attribute name|Values after encryption | Values after decryption (defanged)|
|-------------------------------------------------------------|------------------------|-------------------------|
|Hosts|ksshE7yCpYFX5splhHPWdA==|103[.]83[.]87[.]77|
|Port|OcMHHmJiaimoQKLdGA2XWA== | 1212 |
|KEY|mgScpUrTI8U65jsSKK/AEEgbWPZRYgxiVzDF1ViQVSo=| <V7PV7PV7PV7PV7P����ܻ���"�P�u|
|SPL|vum6UtDYV/iLlinbNPgpCw== |<Xwormmm\>|
|Groub|xeQEWpCGzSKNOvtY8B15kg== |XWorm V7[.]1 |
|USBNM|2hVdxqv86tJTI7gZZjTLvQ== | USB[.]exe |

### C2 code analysis 
Class Handler: ClientSocket
Behavior: Establishes a connection through TCP with Hosts:Port so `103[.]83[.]87[.]77:1212` C2 server, then through `Info` Method gets all computer info of the target machine (username, machine name, Os version, root directory information , UAC, GPU, RAM, CPU, Antivirus, system architecture, etc) then this info gets sent to the server after encryption through AES-256-ECB algorithm with the MD5 hash of the decrypted value of `KEY`. Then it receives data from the server after which the `Messages` class starts handling it. Communication is maintained throufh a keepalive mechanism.

### Command handler (`Messages`) Analysis
Based on what the C2 server has sent, the `Messages` class receives it and handles it accordingly. 
| Command | Arguments | Action / Behavior |
|---|---|---|
| `pong` | None | Resets the ping/pong mechanism by setting `ClientSocket.ActivatePong = False`, sends a `pong` response with the current interval, and resets `ClientSocket.Interval`. |
| `rec` | None | Closes the mutex and restarts the application using `Application.Restart()`, then exits the current process. |
| `CLOSE` | None | Shuts down and closes the C2 socket, then terminates the process. |
| `uninstal1` | None | Calls `Uninstaller.UNS(False, Nothing, Nothing)` to uninstall the malware. |
| `update` | `array(1)`: update parameter; `array(2)`: Base64-encoded compressed payload | Calls the update routine with the update flag enabled, decompresses the supplied payload, and passes it to `Uninstaller.UNS()`. |
| `DW` | `array(1)`: parameter; `array(2)`: Base64-encoded compressed data | Calls `Messages.RunDisk()` with the supplied parameter and decompressed data. |
| `FM` | `array(1)`: Base64-encoded compressed data | Calls `Messages.Memory()` with the decompressed data. |
| `LN` | `array(1)`: file extension/name; `array(2)`: download URL | Downloads a file from the specified URL into the temporary directory using a random filename prefix, then executes it. |
| `Urlopen` | `array(1)`: URL | Calls `Messages.OpenUrl()` with `False`, indicating the URL is opened normally. |
| `Urlhide` | `array(1)`: URL | Calls `Messages.OpenUrl()` with `True`, indicating the URL is opened in hidden mode. |
| `PCShutdown` | None | Executes `shutdown.exe /f /s /t 0` to force an immediate system shutdown. |
| `PCRestart` | None | Executes `shutdown.exe /f /r /t 0` to force an immediate system restart. |
| `PCLogoff` | None | Executes `shutdown.exe -L` to log off the current user. |
| `RunShell` | `array(1)`: shell command | Executes the supplied shell command using `Interaction.Shell()` with the window hidden. |
| `StartDDos` | `array(1)`: parameter | Creates and starts a new thread executing `Messages.TD()`. The thread receives the supplied parameter. |
| `StopDDos` | None | Contains an empty `Try` block in the provided code. Its intended purpose is presumably to stop the DDoS-related thread, but the actual implementation is missing or corrupted. |
| `StartReport` | `array(1)`: parameter | Creates and starts a thread executing `Messages.Monitoring()`. It also attempts to abort existing threads before starting the new monitoring thread. |
| `StopReport` | None | Contains an empty `Try` block in the provided code. Its intended purpose is presumably to stop the monitoring/reporting thread, but the implementation is missing or corrupted. |
| `Xchat` | None | Sends an `Xchat` message containing the victim's ID to the C2 server. |
| `Hosts` | None | Reads the Windows hosts file and sends its path, contents, and victim ID to the C2 server. |
| `Shosts` | `array(1)`: file path; `array(2)`: new file contents | Writes the supplied contents to the specified file and sends a success message to the C2 server. |
| `DDos` | None | Sends the string `DDos` to the C2 server. Appears to be a status or capability notification. |
| `plugin` | `array(1)`: plugin identifier | Checks whether a plugin is stored locally in the registry. If not found, requests it from the C2 server using `sendPlugin`. Otherwise, retrieves, decompresses, and executes the stored plugin through `Messages.Plugin()`. |
| `savePlugin` | `array(1)`: plugin identifier; `array(2)`: Base64-encoded plugin payload | Decodes the plugin payload, stores it in the registry, decompresses it, and executes it through `Messages.Plugin()`. |
| `RemovePlugins` | None | Deletes the registry subkey identified by `Helper.PL` and sends a confirmation message. |
| `OfflineGet` | None | Sends an error message indicating that the offline keylogger is not enabled. |
| `$Cap` | None | Captures a screenshot of the primary display, resizes it to 256 × 156 pixels, compresses it, Base64-encodes it, and sends it to the C2 server with the `#CAP` identifier and victim ID. |

This class particularly confirms remote code execution, a DDoS functionality, Screenshot exfiltration, Registry based plugin storage and execution. 

### Defense evasion checks
Defense Exclusion are directly visible through the `Main` class: the `Add-MpPreference` executes on the current process. Found in the Main.Exclusions method.
No registry persistence was seen, however the malware seems to create its custom registry sub key where it would store its plugins
Malware self deletes through the `Uninstaller` class but only if the C2 server sent the `uninstall` command. Found in the Messages.Read method and the Uninstaller class directly.
Malware also sends all the content of the "\\drivers\etc\hosts" to the C2 server and modifies it according to the C2 server message arguments. Found in the Messages.Read method.
When the server sends the command `Offline Get` the malware responds with `OfflineKeylogger Not Enabled`
The malware sends a base64 version of the screenshot + appended values (SPL value and the Helper.ID() value) to the C2  server after it sends the command `$Cap`. Found in the Messages.Read method 


### Updated Hypotheses: 
- The base64 blobs are the encrypted config (C2, port, mutex) | confirmed
- The sample connects to a C2 over a raw TCP socket | confirmed
- It receives a command set from the C2 (`RunShell`, `StartDDos`, ...) | confirmed
- It runs PowerShell to add Defender exclusions |  confirmed
- It persists through the registry | open 
- It deletes itself using a batch file | confirmed
- It modifies the hosts file | confirmed
- It queries installed antivirus via WMI 
- It loads plugins or .NET assemblies sent by the C2 | confirmed + stores it in a custom registry sub key
- It includes an offline keylogger | rejected

### Open questions for dynamic analysis: 
What is the behavior of the C2 server?
Observe if the malware has anti sandboxing behavior, as nothing in the decompiling code shows it 
Observe whether there is a worm behavior or not
