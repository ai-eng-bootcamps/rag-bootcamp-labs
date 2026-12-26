# Foghorn: address on the suppression list

Foghorn will not send to an address on its suppression list. Addresses are added automatically after a hard bounce (the mailbox does not exist or the domain rejects us) or after a spam complaint relayed by the mailbox provider. Suppression covers every category, transactional ones included: reset links, grant notices and address confirmations are all dropped, and each is logged as `suppressed`.

Check: `nimctl foghorn suppression show <address>` returns the reason, the date and the provider's response text.

Removing an entry:

- Bounce: `nimctl foghorn suppression remove <address>`, once the customer confirms the mailbox works. A temporary outage at their provider is the common story.
- Complaint: remove only on the owner's explicit request. Providers punish senders who keep mailing complainers.

If the address bounces again within 24 hours it goes back on the list, and the entry is then locked for 30 days.
