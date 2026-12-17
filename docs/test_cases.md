
# CollatRisk - Test Cases

| Test ID | Scenario | Expected Result |
|---|---|---|
| TC01 | Valid property upload | Records accepted |
| TC02 | Missing required column | Validation error |
| TC03 | Duplicate property ID | Duplicate warning |
| TC04 | Ownership mismatch | 30 points added |
| TC05 | Encumbrance detected | 25 points added |
| TC06 | Missing documents | 15 points added |
| TC07 | High valuation difference | 20 points added |
| TC08 | High total risk score | High-risk category |
| TC09 | Download report | CSV exported |
| TC10 | Filter by city | Matching records displayed |

## Expected Business Outcome

The application should allow users to identify
property records that require additional review.

All high-risk classifications should show
the underlying risk reasons.