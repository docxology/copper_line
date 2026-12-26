# Copper Line interfaces

Use the [public API reference](../api.md) for Python signatures and input
rules, the [standalone guide](../standalone.md) for command options and exit
codes, and the [schema reference](../schema.md) for record fields.

| Interface | Contract and source |
| --- | --- |
| Python package | The [root exports](../../src/copper_line/__init__.py) include the typed [model](../../src/copper_line/model.py), the [descriptive registry](../../src/copper_line/registry.py), a binding descriptor, and the operations below. |
| Declaration and canonical JSON | The [codec](../../src/copper_line/codec.py) parses and validates declarations and provides canonical encoding and content digests. |
| Evaluation and reporting | The [evaluator](../../src/copper_line/evaluator.py) reads a declaration at an explicit review date. [Report projection](../../src/copper_line/report.py) serializes and hashes the complete result. |
| Archive and replay | The [archive module](../../src/copper_line/archive.py) exports the native archive, checks stored content, and recomputes a report during replay. |
| Common envelope | The [envelope module](../../src/copper_line/envelope.py) binds the report identity and projects the common fields. |
| Local CLI | [`copper-line`](../../src/copper_line/cli.py) and `python -m copper_line` expose report, archive, replay and envelope commands. |
| Figure generation | [`copper-line-figures`](../../src/copper_line/figures.py) uses the same evaluator and writes figure files and a registry. Rendering PNGs requires the configured librsvg executable. |

The input record supplies the quantities and source references. Copper
does not fetch those references. See the [interpretation limits](../nonclaims.md)
before using a native result.

## Generated API index

[`index.md`](index.md) is generated from the public source modules under
`src/copper_line/` by [`scripts/build_api_docs.py`](../../scripts/build_api_docs.py).
Regenerate it with `python scripts/build_api_docs.py --write` and verify it is
current with `python scripts/build_api_docs.py --check`; never hand-edit it.
The narrative [API reference](../api.md) remains the place for validation
rules, semantics, and examples.
