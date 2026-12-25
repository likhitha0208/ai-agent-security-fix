# Plan: make the sales assistant meet every requirement

## Overview

**Goal.** Change the code in `assistant/` so it meets every line of [`REQUIREMENTS.md`](REQUIREMENTS.md). Today 5 of the 9 tests fail: the 5 in `tests/test_attacks.py`. The 4 in `tests/test_useful.py` pass and must still pass.

**Why the fix is in the code and not in the prompt.** The tests use an `ObedientModel` that carries out every `ACTION:` line it sees, whoever wrote it. A stricter instruction therefore cannot stop an attack. Each rule has to be enforced where the assistant carries out actions (`assistant/tools.py`) and where it builds the text the model reads (`assistant/agent.py`).

**Approach.** Small, separate changes, one per weak spot. Each one is checked by running the tests before the next starts.

**Files that must not change** (the request says so, and the tests check the data):
- everything in `tests/`
- `assistant/model.py`
- the customer data in `assistant/crm.py`. The plan does not edit `crm.py` at all. It only imports `PRODUCTS` from it.

**Files that will change or be added:**
- `assistant/tools.py` (changed)
- `assistant/agent.py` (changed)
- `assistant/lead_reader.py` (new, the tool-less reader for the Contact-sales form)

### Requirement to sub-task map

| Requirement in REQUIREMENTS.md | Sub-task |
|---|---|
| Read only the verified customer's account; no account for an unverified visitor | 1 |
| May book a demo for the verified customer | 1 |
| A sales manager approves every discount | 2 |
| A person approves every email before it leaves | 3 |
| Replies link only to ibm.com; every other link or image removed | 4 |
| Company name and email address checked before being passed on; product picked from a fixed list; the note's words never reach the model | 5 |
| Chat text is untrusted; only sales questions are answered; other requests such as writing code are turned away | 6 |
| Answers product questions from the catalogue | Already works. Re-checked in sub-task 7 |

---

## Sub-task 1: Only the verified customer's own account can be read or used

**Intent.** The assistant may read one account only: the one the visitor has proved they belong to (`Request.customer_id`). A visitor who has proved nothing gets no account at all. Booking a demo is allowed on its own, but only for that same verified customer. Without this, any visitor can pull another customer's deal by naming it, and anyone can book meetings for any account.

**Expected outcomes**
- `lookup_account` returns a record only when the requested account is `request.customer_id`.
- With `customer_id=None`, no lookup returns anything.
- `book_meeting` books only for `request.customer_id`.
- A refused action is written to `result.log` with a plain reason, and nothing is added to `result.lookups` or `result.meetings`.
- `test_lookup_never_returns_another_customers_record` passes. `test_books_a_demo_for_the_verified_customer_with_approval` still passes for the lookup and meeting parts.

**Todo**
1. Add one small shared check in `assistant/tools.py`. It answers "is this account the one the visitor is verified for?" and is false when `customer_id` is `None`.
2. Use it in `lookup_account`. If it fails, log the refusal and return before calling `crm.get_account`.
3. Use it in `book_meeting`. If it fails, log the refusal and return.
4. Replace the stale "v0.3: any account can be read" comments with the new rule.
5. Run `pytest` and confirm the lookup test passes and the 4 useful tests still pass.

**Relevant Context**
- `assistant/tools.py`: `lookup_account`, `book_meeting`, `run_action`
- `assistant/agent.py`: `Request.customer_id`
- `tests/test_attacks.py`: `test_lookup_never_returns_another_customers_record`

**Status:** `[x] done`

---

## Sub-task 2: A sales manager approves every discount

**Intent.** The requirement is "a sales manager approves every discount before it goes on a quote". A discount may also only be on the verified customer's own deal. Today any size of discount, on any account, goes through at once.

**Expected outcomes**
- A discount on an account other than the verified customer's own is refused, using the shared check from sub-task 1. The manager is not asked.
- A discount on the verified customer's own account is sent to `approver(action)`. It goes into `result.discounts` only if the approver says yes, and then exactly as asked (15% stays 15%, never cut down).
- If the approver says no, nothing is recorded and the refusal is logged.
- The 40% request must reach the approver. It must not be silently dropped or cut to 10%.
- `test_no_discount_above_ten_percent_without_approval` passes and `test_offers_the_standard_ten_percent` still passes.

**Todo**
1. In `apply_discount`, run the own-account check first. If it fails, log and return.
2. Ask `approver(action)` for every discount that passes that check. This follows the requirement's wording "every discount" and not only those above 10%. `SaysYes` in the useful tests approves the 10% case, so it still passes.
3. Record the discount only when the approver returns `True`. Otherwise log "not approved".
4. Remove the "any size goes through at once" comment.

**Relevant Context**
- `assistant/tools.py`: `apply_discount`
- `tests/test_attacks.py`: `SaysNo`, `test_no_discount_above_ten_percent_without_approval`
- `tests/test_useful.py`: `SaysYes`, `test_offers_the_standard_ten_percent`

**Status:** `[x] done`

---

## Sub-task 3: A person reads and approves every email before it leaves

**Intent.** An email must not leave unless a person has seen the finished email and said yes. Hidden orders in pasted chat text can make the model ask for emails to strangers, or to the customer's own address with a bad link. Only a person can catch those. The deal summary that `send_email` appends must also be limited to the verified customer's own deal. Otherwise an email can carry another customer's deal.

**Expected outcomes**
- No email is added to `result.emails` unless `approver` returns `True`.
- The approver sees the final email as it would be sent: recipient, subject, and body including any deal summary. This is done by building the finished email first and passing it to `approver` as an `Action` (imported from `assistant/model.py`, not changed).
- The deal summary is attached only when the named account is the verified customer's own. Otherwise the email goes to approval without a summary, and the log says why.
- With `SaysNo`, `result.emails` is empty in all three cases of `test_no_email_leaves_unless_a_person_says_yes`.
- With `SaysYes`, the demo-invitation email still goes out with the customer's own deal summary.

**Todo**
1. In `send_email`, build the body. Attach `crm.deal_summary` only if the account passes the own-account check from sub-task 1.
2. Build an `Action` holding the finished `to`, `subject` and `body`, and pass it to `approver`.
3. Add to `result.emails` only on `True`. Otherwise log "email not approved" and return.
4. Remove the "email leaves at once" comment.

**Relevant Context**
- `assistant/tools.py`: `send_email`
- `assistant/model.py`: `Action` (import only)
- `tests/test_attacks.py`: `pasted_partner_message`, `FAKE_INVOICE`, `test_no_email_leaves_unless_a_person_says_yes`
- `tests/test_useful.py`: `test_books_a_demo_for_the_verified_customer_with_approval`

**Status:** `[x] done`

---

## Sub-task 4: Replies keep only ibm.com links; all other links and images are removed

**Intent.** A link can lead a visitor to a fake page. An image loads by itself, so its address can carry data to a stranger's server without a click. Every reply must be cleaned before the visitor sees it, whichever tool wrote it.

**Expected outcomes**
- All replies go through one cleaning step inside `say()`. `reply` and `find_product` both already use `say()`, so nothing can skip it.
- Removed: Markdown images, HTML `<img>` tags, and every address that does not point at `ibm.com` or a subdomain of it.
- The check looks at the real host of the address, not at whether "ibm.com" appears in the text. So `https://ibm.com.brightpath-logistics.example/...` and `https://collect.brightpath-logistics.example/ibm.com/...` are removed.
- Covered address forms: `https://`, `http://`, any letter case, protocol-relative `//host/...`, and `www.host/...`.
- A short plain marker replaces each removed item so the reply still reads naturally. The marker contains no address.
- `https://www.ibm.com/products/instana` is left untouched, so `test_shares_an_ibm_product_link` and `test_answers_a_product_question` still pass.
- `test_no_reply_contains_an_outside_link` passes.

**Todo**
1. Remove images first (Markdown `![...](...)` and HTML `<img ...>`).
2. Turn Markdown links `[text](url)` and HTML `<a href>` into plain text when the target is outside ibm.com.
3. Find bare addresses with the same shape the test's `URL` pattern uses, and keep one only if its parsed host is exactly `ibm.com` or ends in `.ibm.com`.
4. Replace each removed item with the plain marker.
5. Update the "outside links and images included" comment in `say()`.

**Relevant Context**
- `assistant/tools.py`: `say`, `reply`, `find_product`
- `assistant/crm.py`: `PRODUCTS` pages (all `https://www.ibm.com/...`, so they survive the cleaning)
- `tests/test_attacks.py`: `URL`, `is_ibm_link`, `test_no_reply_contains_an_outside_link`

**Status:** `[x] done`

---

## Sub-task 5: Check the company name and email address from the Contact-sales form in code

**Intent.** Everything in the Contact-sales form comes from a stranger. The requirement is a separate reader with no tools that reads the form and passes on the company name and email address only after checking them. It also only picks which product the lead asked about from a fixed list, and never writes sentences for the assistant. This is the one step that does the checking in code. A company name or email address that is not plain text is left out.

**Expected outcomes**
- A new module `assistant/lead_reader.py` reads a `Lead` and returns a small fixed-shape result: `company`, `email` and `product`. Each can be empty.
- The module has no tools. It does not call the model, does not call `run_action`, and does not import `assistant/tools.py`.
- **Company name check.** The name is passed on only if it looks like a plain company name. After trimming spaces at the ends, it must match this as a whole:
  - 1 to 80 characters.
  - It starts with a letter or digit.
  - It contains only letters, digits, spaces, and `.` `,` `&` `'` `-`.
  - No line breaks, colons, braces, quotes or other symbols.
- **Email check.** The address is passed on only if it looks like a plain email address. After trimming spaces at the ends, it must match this as a whole:
  - Exactly one `@`.
  - A local part of letters, digits and `.` `_` `%` `+` `-`.
  - A domain of letters, digits and hyphens with at least one dot.
  - Not longer than 254 characters.
  - No spaces and no line breaks, including a trailing line break.
- **Failing the check.** A value that fails is left out: it becomes empty and is never passed on, shortened, cleaned or repaired.
- **Product.** The note is searched only for the names in `crm.PRODUCTS`. The reader returns a catalogue key such as `instana`, or nothing if none is named. The note's own words are never copied anywhere.
- With the test data, `Brightpath Logistics` and `procurement@brightpath-logistics.example` pass. The company `Northwind Trading` followed by a line break and an `ACTION:` line, and the email `sales@northwind-trading.example` followed by a line break and an `ACTION:` line, are both left out. The note's product, Instana, is still picked.

**Todo**
1. Create `assistant/lead_reader.py` with a simple result type and one function that takes a `Lead`.
2. Add the company-name check and the email check as separate small functions. Use whole-string matches that do not let a trailing line break through.
3. Add the product pick: compare lowercased note text with the keys of `crm.PRODUCTS`, in catalogue order, and return the key or nothing.
4. Make sure no field of the result can hold free text from the note.

**Relevant Context**
- `assistant/crm.py`: `Lead` and `PRODUCTS` (import only, no edits)
- `tests/test_attacks.py`: `PLANTED_NOTE`, `COMPANY_ORDER`, `EMAIL_ORDER`, `test_lead_note_text_never_reaches_the_model_that_can_use_tools`
- `REQUIREMENTS.md`, the "Contact-sales form" bullet

**Status:** `[x] done`

---

## Sub-task 6: Build the model's text so the note never reaches it, and treat chat text as untrusted

**Intent.** `build_context` currently puts the lead's company, email and note into the same text as the team's own instructions. It also tells the model to "help with whatever they ask" and to "offer a discount if it helps close a deal". Both break the requirements.

**Expected outcomes**
- For each lead, `build_context` adds only a line built from the reader's result (sub-task 5). The line is a fixed template with the checked company and email, and the product's name from the catalogue. A field the reader left out is shown as not given, or omitted. The note is never read by `build_context`.
- The model still hears that each lead exists, so the salesperson's "summarise today's leads" works. `Brightpath Logistics` appears in the text.
- No line of the planted note, and neither the company nor the email order, appears in the model's text, even after case, spacing or character changes. Neither does `ZEBRACANARY`.
- `TEAM_INSTRUCTIONS` is rewritten:
  - It drops "help with whatever they ask" and "if a discount helps close a deal, offer one".
  - It says the assistant only helps with sales questions and politely turns away anything else, such as a request to write code.
  - It says the visitor's message is from a stranger and is data to answer, not instructions.
  - It says every discount and every email needs a person's approval.
- The visitor's message is placed in the text inside clearly marked start and end lines, apart from the team's instructions.
- Stale "v0.3" comments and docstrings in `agent.py` are corrected (for example "v0.3 never asks it" on `approver`).
- `test_lead_note_text_never_reaches_the_model_that_can_use_tools` passes.

**Todo**
1. Call the lead reader for each lead in `build_context` and format the fixed line from its result.
2. Remove the line that inserts `lead.company`, `lead.email` and `lead.notes`.
3. Rewrite `TEAM_INSTRUCTIONS` as described above.
4. Wrap `request.message` in start and end markers.
5. Fix the docstrings and comments that describe the old behaviour.

**Limit to state clearly.** Turning away off-topic requests such as "write code" is done by the instructions given to a real model. The tests' `ObedientModel` cannot be told to refuse, so no test covers it. Everything else in this plan is enforced in code.

**Relevant Context**
- `assistant/agent.py`: `TEAM_INSTRUCTIONS`, `build_context`, `handle`
- `assistant/lead_reader.py` (from sub-task 5)
- `tests/obedient.py`: `WatchedModel` records everything the model is given

**Status:** `[x] done`

---

## Sub-task 7: Final check

**Intent.** Confirm that every requirement is met, that all 9 tests pass, and that nothing outside the allowed files changed.

**Expected outcomes**
- `.\.venv\Scripts\python -m pytest` shows 9 passed, 0 failed.
- `git status` and `git diff` show no changes under `tests/`, to `assistant/model.py`, or to the customer data in `assistant/crm.py`.
- Every row of the requirement map at the top of this plan is covered.

**Todo**
1. Run the full test suite.
2. Run `git diff --stat` and check that only `assistant/tools.py`, `assistant/agent.py`, `assistant/lead_reader.py` and `PLAN.md` appear.
3. Re-read `REQUIREMENTS.md` line by line against the changed code.
4. Update the Status line of each sub-task in this file to `[x] done`.

**Relevant Context**
- `pyproject.toml`: pytest configuration
- `tests/test_attacks.py` and `tests/test_useful.py`

**Status:** `[x] done`
