# Contributing

Thanks for helping other learners find good Chinese resources. You don't need to know how to code.

## What belongs here

A resource should:

- Be useful for learning Mandarin Chinese.
- Have a usable free tier. Paid-only products are not listed.
- Open its core content without an account. Resources that need a login for some features are welcome, but the `login` field must say so.
- Be active, or clearly kept as an archive.
- Be a legitimate site or project: no piracy, adult content, gambling, scams or affiliate links.
- Have one entry. Search `data/resources.json` for the URL before adding another.

We list competing products by the same standard. If you maintain the resource you are adding, say so in the pull request.

## Add a resource

1. Edit `data/resources.json` and add an object to `resources`.
2. Run `python3 scripts/build.py` to regenerate `README.md`.
3. Commit both `data/resources.json` and `README.md`.
4. Open a pull request titled `Add <name>`.

If you cannot run the script, open the pull request with the JSON change only and a maintainer will regenerate the README.

### Fields

| Field | Required | Notes |
|---|---|---|
| `id` | yes | Lowercase letters, digits and dashes; unique; never rename an existing id. |
| `name` | yes | The name as the owner writes it. |
| `url` | yes | Homepage or the most useful entry page. |
| `description` | yes | One original sentence, at most 220 characters. Say what it is and why it helps. |
| `goal` | yes | One of: `characters`, `dictionaries`, `hsk`, `grammar`, `reading`, `listening`, `speaking`, `video`, `flashcards`, `tools`, `data`, `community`. |
| `pricing` | yes | `free` or `freemium`. `paid` is rejected because paid-only products are out of scope. |
| `login` | yes | `none` if the core content opens without an account; `partial` if some features need one. |
| `levels` | yes | Non-empty array of `beginner`, `intermediate`, `advanced`. |
| `platforms` | yes | Non-empty array of `web`, `ios`, `android`, `desktop`, `chrome`, `youtube`, `podcast`, `anki`, `data`. |
| `ours` | no | Maintainers only, for the HanziSkills team's own resources. |

Example:

```json
{
  "id": "example",
  "name": "Example",
  "url": "https://example.com/",
  "description": "One sentence explaining what it is and why it helps.",
  "goal": "dictionaries",
  "pricing": "free",
  "login": "none",
  "levels": ["beginner", "intermediate"],
  "platforms": ["web"]
}
```

## Fix or remove an entry

- **Moved or dead link:** update `url`, or remove the entry and say why in the pull request.
- **Wrong level, goal or tag:** edit the field and run the build script.
- **Paid-only or login-walled:** remove it, or change the fields if the site still has a usable free tier.

## Checks

Every pull request runs `python3 scripts/build.py --check`, which fails when the JSON is invalid or `README.md` is out of date.

A weekly workflow runs `python3 scripts/check_links.py`. It fails only on `404`/`410`; `401`/`403`/`405`/`429` are reported as "blocked" because many sites reject bots.

## Disclosure

This list is maintained by the HanziSkills team. HanziSkills itself is marked **ours** in the README. Contributions that add or change entries for the maintainers' own products must say so in the pull request.
