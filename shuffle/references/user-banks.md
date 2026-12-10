# User banks

The user can keep their own banks. They are stored in `~/.shuffle/banks/` (or `$SHUFFLE_HOME/banks/`), outside the skill, so updates do not erase them, and every agent on the machine shares them.

```bash
python3 <this skill's folder>/scripts/banks.py add NAME --description "What it is for" --from "a,b,c"
python3 <this skill's folder>/scripts/banks.py add NAME --description "What it is for" --file items.txt
python3 <this skill's folder>/scripts/banks.py remove NAME
```

- Add or remove a bank only when the user asks.
- Use their items as given. Write the description in one line, so that you will know later when to draw from the bank.
- Use `--file` if an item contains a comma.
- A name such as `fonts/mine` joins the `fonts` folder: drawing from `fonts` then includes it.
- Built-in banks cannot be removed or replaced. To change a user bank, edit its `.txt` file.
