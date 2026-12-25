# TrustLens

**See what an AI agent tried to do, and what stopped it.**

TrustLens is a one-page web app built on a sales assistant whose safeguards are enforced in code. It runs the assistant with the worst-case model, one that obeys every instruction it finds, and shows each action the model attempted, with a verdict and a reason.

## Who it is for

- **Security and compliance leads** at companies that want to put an AI agent in front of customers. They need to show an auditor or a manager that the agent is controlled.
- **Sales operations teams** that want an assistant to book demos and draft emails without risking a leaked deal or an unapproved discount.
- **Teams building AI agents** who want a visible way to test and demonstrate their own safeguards.

## What it is worth to them

- **Proof, not promises.** The safeguards hold even when the model obeys an attacker, so a model that gets tricked cannot do more damage than the page shows.
- **Fewer expensive mistakes.** A leaked deal, an unapproved 40% discount or an email to a stranger each costs more than the tool.
- **A faster security review.** An auditor can watch an attack get blocked, with the reason, instead of reading a policy document.
- **Safer lead handling.** Lead Radar ranks Contact-sales leads from checked facts only, so a poisoned form cannot steer the assistant. It still gives the sales team a clear "who to call first" list.

## What it does today

- Own-account only: a visitor can read and book only for the customer they proved they are.
- Every discount and every email waits for a person to approve it.
- Replies keep only ibm.com links. Other links and images are removed.
- A separate reader with no tools checks the Contact-sales company name and email address and picks the product from a fixed list. The note's words never reach the model.
- Run the page with `python -m trustlens.server` and open http://127.0.0.1:8765.

## Honest limits of this first version

- The model is a stand-in, not a real AI model. The data is invented. The page runs on your own computer only.
- Turning away off-topic requests is left to the model's instructions, so it is not enforced or tested in code.
- The approver on the page is a Yes/No switch, not a real approval screen.

## Next upgrade

An Approval Desk: pending discounts and emails appear as cards for a sales manager to approve or reject, and the visitor's chat updates live.
