# Design records

These files record why the chip was built this way and how each requirement is checked. For the chip description and pinout, start at the [Tiny Tapeout datasheet source](../docs/info.md). For the walkthrough and layout, see the [project report](../WRITEUP.md).

| Record | What it contains |
|---|---|
| [00 Project status](00_status.md) | Gate approvals and open sign-off items |
| [01 Requirements](01_requirements.md) | Competition rules, protocol targets and project goals |
| [02 Specification](02_spec.md) | Measurable behavior, including the pin interface and timing |
| [03 Architecture options](03_arch_options.md) | Candidates considered before choosing the shared issue engine |
| [04 Decisions](04_decisions/) | Architecture, interface and encoding decisions |
| [05 Microarchitecture](05_microarch/README.md) | Block diagram, block records and sequence diagrams |
| [06 Verification plan](06_verif_plan.md) | Acceptance, system, integration and unit tests |

- [Traceability table](trace.md): find the specifications and tests linked to a requirement.
- [Evaluations](evals/) and [change requests](changes/): read the evidence and the decisions it informed.
- [Tasks](tasks.md) and [journal](journal.md): find work by task ID or follow it in session order.

[Repository overview](../README.md)
