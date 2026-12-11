# Welcome to Northline

**From Sam West, workshop supervisor**

When the desk rings, the first question is usually “which visit?” A pump gauge can be here today and have a certificate from last winter. An asset tag belongs to a customer, and the job number identifies one visit. Ask for the job number if a report is about a particular delivery.

Ruth Ellis books equipment in and agrees return dates. Imani Cole claims work at the bench and submits either readings or a signed worksheet reference. I release certificates. A failed calibration still gets a certificate so the customer has a record of what we found. Desk staff also use the register to plan upcoming recalls.

## Your first morning

Start the local stack and load the sample workshop as described in the [README](../README.md). Issue yourself a desk token and open the API docs. A useful first look is the bench queue, followed by the event history for a job you recognise in it. There are two customers with an instrument tagged PG-14. Their serial numbers and service histories are different.

Three demo logins mirror the rota. Each is local to your database.

| Login | Role | A typical action |
| --- | --- | --- |
| desk | Service desk | Book an instrument or agree its service plan |
| bench | Technician | Claim a visit and enter the bench result |
| release | Supervisor | Review the completed record and issue its certificate |

## Working with the team

Start a ticket branch from the latest main. Put the ticket ID and a short description in the branch name. Keep a PR focused on the reported behaviour and describe the evidence that convinced you the change works. For changes to a customer-visible contract, explain what existing callers will see. CI uses PostgreSQL and runs the same checks available through Compose.

Ruth can clarify what a customer meant. Imani can describe what was on the bench. Bring questions about release policy to me, and questions about an implementation decision to the senior backend developer. In this exercise you can reach any of us in the accompanying conversation.

Once your local copy is running and you can see the desk queue, let the team know you are ready for your first ticket.
