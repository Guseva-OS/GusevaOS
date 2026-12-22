# GSL / Системный язык GSL

GSL is the system programming language developed in the Guseva OS project.

The documented bootstrap toolchain generates intermediate C code, uses Clang to produce object code, and links the EFI image using rust-lld together with platform-specific objects. A self-hosted toolchain is not claimed.

```mermaid
flowchart LR
    A["GSL sources"] --> B["Python bootstrap"]
    B --> C["Generated C"]
    C --> D["Clang / objects"]
    D --> E["Linker + platform objects"]
    E --> F["EFI image"]
```

![GSL build toolchain](../architecture/build-toolchain.webp)

*Illustration of the documented bootstrap chain.*

## Language notation / Конструкции языка

| Construct | Meaning |
|---|---|
| action | Action declaration |
| input | Typed input |
| output | Result type |
| invoke | Invocation with a result |
| vary | Mutable local value |
| when | Conditional block |
| produce | Return value |

This is a descriptive language overview, not an executable sample or compiler specification. Source excerpts are published only after explicit review by the project owner.

[Project website](https://osguseva.ru)
