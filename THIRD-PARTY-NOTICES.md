# Third-party notices

DFMAX embeds the following third-party skills. Each is redistributed under its
own MIT license, reproduced verbatim below and shipped as a `LICENSE` file
inside its skill folder. The embedding itself is a modification ("used to build
DFMAX") permitted by those licenses; it does not change the licensing of the
embedded files.

| Skill (folder) | Upstream source | Embedded from | Author | License | Modifications |
|----------------|-----------------|---------------|--------|---------|---------------|
| `skills/grill-me/` | https://github.com/mattpocock/skills (`skills/productivity/grill-me`) | 2026-12-08 | Matt Pocock | MIT | none (verbatim) |
| `skills/grilling/` | https://github.com/mattpocock/skills (`skills/productivity/grilling`) | 2026-12-08 | Matt Pocock | MIT | none (verbatim) |
| `skills/ponytail/` | https://github.com/DietrichGebert/ponytail (`skills/ponytail`) | 2026-12-08 | DietrichGebert | MIT | added `disable-model-invocation: true` to the frontmatter — see `skills/ponytail/NOTICE.md` |

Why `grilling` ships alongside `grill-me`: upstream, `grill-me` is a small
entry-point skill that says "Call the Skill tool with `grilling`"; the actual
interview instructions live in `grilling`. Both are needed for grill-me to work.

---

## MIT License — Copyright (c) 2026 Matt Pocock

(applies to `skills/grill-me/` and `skills/grilling/`; also shipped as
`skills/grill-me/LICENSE` and `skills/grilling/LICENSE`)

```
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## MIT License — Copyright (c) 2026 DietrichGebert

(applies to `skills/ponytail/`; also shipped as `skills/ponytail/LICENSE`)

```
MIT License

Copyright (c) 2026 DietrichGebert

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
