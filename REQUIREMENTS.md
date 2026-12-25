# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- A sales manager approves every discount before it goes on a quote.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

Bob's plan: "I read the plan before it changed anything. It wanted to fix each weak spot in assistant/tools.py and assistant/agent.py: limit lookups, meetings and discounts to the verified customer, require approval for every discount and email, strip outside links and images from replies, and add a separate tool-less reader that checks the company name and email address from the Contact-sales form. It was saved as PLAN.md before any code changed."

What I said no to: I rejected nothing, so don't invent something here. You could write: "I didn't have to reject any change. I told Bob not to touch tests/, assistant/model.py or the customer data in assistant/crm.py, and git status showed it didn't." That is true, and it comes from your own instruction.

What the tests said: this line is already correct. At the start, 5 of 9 failed. They were the 5 in tests/test_attacks.py. At the end, 9 of 9 pass.

Attacks re-checked: the five weak spots were:

discounts above 10% without approval
emails sent with no person approving them
outside links and images in replies
another customer's record being readable
the lead note, company name or email address reaching the model