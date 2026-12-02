### File structure after dnspy decompilation:

|Namespace|Classes|
|---------|-------|
| - | Module, Settings |
| My | MyApplication, MyComputer, MyProject|
| Stub | AlgorithmAES, ClientSocket, Helper, Main, Messages, Uninstaller|

### Entrypoint: 
Stub.Stub.Main (todo: find the address)

Classes and method names are readable 

### Overview of what the sample is doing
Decrypts base64 Strings --> Creates Mutex --> Prevents computer from turning off due to inactivity --> establishes a connection with a C2 host after decryption of encrypted blobs -->  Sends encrypted computer info to server -->  