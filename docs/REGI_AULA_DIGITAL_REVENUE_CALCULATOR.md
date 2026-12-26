# REGI — Aula Digital revenue scenario calculator

A local, offline calculator for estimating proceeds from user-supplied sales and fee assumptions.

## Example

```bash
python scripts/regi_aula_digital_revenue_calculator.py \
  --price-eur 9.90 --units 20 \
  --platform-percent 8 --fixed-fee-per-sale-eur 0.35 \
  --refunds-eur 9.90 --reserve-percent 15 \
  --fixed-setup-cost-eur 0
```

## Calculation order
1. Gross revenue = unit price × units.
2. Percentage platform fee = gross × assumed percentage.
3. Fixed transaction fees = assumed fee per sale × units.
4. Subtract user-entered refunds.
5. Apply the user-entered hypothetical reserve percentage to the nonnegative remainder.
6. Subtract one-time setup cost to show net after setup.

## Important limits
- Every fee, refund and reserve value is an assumption supplied by the user; no platform rates are looked up or verified.
- The reserve is not a tax estimate, tax liability, VAT calculation or accounting result.
- The calculator does not validate real sales or connect to a store, bank, payment processor or customer records.
- It performs no network requests, publishing, spending or external actions.
- Use current official platform terms and qualified local advice for real commercial decisions.
