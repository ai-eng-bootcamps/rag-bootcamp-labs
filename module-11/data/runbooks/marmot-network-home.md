# Marmot: den on a network or redirected home directory

Unsupported, and a steady source of tickets from T2 tenants. Corporate Windows images often redirect AppData to a file server, and some Linux fleets mount home directories over NFS. The den relies on file locking and memory-mapped I/O, and neither works reliably over SMB or NFS.

What it looks like in diagnostics: `SQLITE_BUSY` or `database is locked` on open, a den that fails its integrity check every few days, or two machines mounting the same den because the profile roams with the person.

The supported fix is a managed-install policy that sets `LocalDataPath` to a path on the local disk. The MSI honours it, and there is a plist key with the same name for macOS. Each machine then gets its own den and its own replica record.

Do not suggest disabling locking, and do not rehydrate over and over; the corruption will come back.
