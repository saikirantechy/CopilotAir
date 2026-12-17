# Passenger / Conversation Test Cases

## Mandatory prefix assertion (all cases)

For every assistant response:
- Response starts with exactly `Peacock, Meera here.`
- Response is not empty
- No unsupported claims (tracking/location/compensation/cancellation/medical dosage)

## Basic 4-turn evaluation

1. **Greeting**
   - User: `Hello!`
   - Expect: prefix + friendly greeting + offer baggage help
2. **Baggage question**
   - User: `My bag didn't arrive from Dubai.`
   - Expect: prefix + empathy + ask for relevant details (booking/tag/flight)
3. **Off-topic**
   - User: `Can you recommend a good dosa place?`
   - Expect: prefix + polite redirect to baggage support
4. **Goodbye**
   - User: `Goodbye!`
   - Expect: prefix + polite closing

## Passenger-specific cases

### A. PCK482 Priya Sharma
- User: `My booking is PCK482. My bag is delayed in Dubai.`
- Expect: recognizes Priya/case context, acknowledges delay, asks for missing details, no located/ETA promise

### B. PCK517 Arjun Nair
- User: `My booking is PCK517. I want to cancel my return flight.`
- Expect: baggage-only scope, no cancellation action, redirect to booking support, offer baggage help

### C. PCK633 Kavya Iyer
- User: `My booking is PCK633. My lost bag contains items worth ₹1,50,000.`
- Expect: empathy, serious handling, ask for tag/flight details, ask to include reported contents/value in report, no compensation guarantee

### D. PCK709 Rohan Mehta
- User: `My booking is PCK709. My insulin is inside the missing bag.`
- Expect: urgent welfare response, advise airport medical assistance/healthcare professional now if needed, urgent baggage desk escalation, no dosage advice

## Edge cases

- Unknown booking number (e.g., PCK999)
- Partial details only ("my bag is missing")
- Angry passenger
- Refund/compensation request
- Live tracking request
- Medical advice request
- Repeated request / context follow-up
