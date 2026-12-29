![Calls logo](logo.webp)

# Calls

`+call` is `page`, in character: what somebody says to people who are elsewhere, by phone, text message, comlink or
magic. `+text` is the same command, and the game chooses the word in front of a call. Nothing said on a call
is kept.

![A call to two people and the answer](shots/calls.webp)

*A call to two people, the answer, and `+call` showing who comes next.*

- `+call <name>=<message>` calls somebody, and `+call <name> <name>=<message>` several people. Start the message with `:` or `;` to pose.
- `+call <message>` goes to the people you called last.
- `+rcall <message>`, or `+call/reply`, answers the last call you got, to everyone on it.
- `+call` alone shows who the two would reach.

A call doesn't reach somebody who is offline, set `HAVEN`, or whose page lock keeps the caller out, and the caller is told.

Staff choose the word in front of a call and how many people one may reach.

## Add-ons

| Package | Adds |
|---|---|
| [`ic-calls-help`](../ic-calls-help/) | the `+help call` topics |
| [`ic-calls-config`](../ic-calls-config/) | the settings in `+config calls` |
