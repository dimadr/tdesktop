# Telegramita Mieru runtime

Windows builds require the locally supplied Mieru 3.41.0 executable at:

```text
tools/mieru/3.41.0/mieru.exe
```

The executable is intentionally ignored by Git and is copied next to
`Telegram.exe` by CMake. Its expected SHA-256 is:

```text
AEFE103C6DF08ACDCFC5A72E9F9999482B69E53BFF07F5A301D23E7A67AB13C0
```

Do not download or substitute another Mieru version during the build.

Windows builds require -DDESKTOP_APP_DISABLE_AUTOUPDATE=ON so official
updates cannot replace the Mieru integration.
