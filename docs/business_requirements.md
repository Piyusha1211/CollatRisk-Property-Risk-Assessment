
# Business Requirements Document

## Project Name
CollatRisk - Property Collateral Risk Intelligence

## 1. Business Problem

Financial institutions use property as collateral
when providing secured loans.

Property information may contain:
- Ownership inconsistencies
- Existing encumbrances
- Valuation differences
- Missing documentation

Manual investigation can be time-consuming.

## 2. Business Objective

Develop a decision-support application that
organizes property information and identifies
records requiring additional verification.

## 3. Stakeholders

- Credit managers
- Legal verification teams
- Product owners
- Engineering teams
- Bank operations teams

## 4. Functional Requirements

FR01: The system must accept property CSV files.

FR02: The system must validate required fields.

FR03: The system must calculate risk scores.

FR04: The system must classify properties by risk.

FR05: The system must display risk analytics.

FR06: The system must allow individual property review.

FR07: The system must generate downloadable reports.

## 5. Non-Functional Requirements

- Simple user interface
- Clear risk explanations
- Data validation
- Reliable calculations
- Readable reporting

## 6. Business Success Metrics

- Property assessment turnaround time
- Percentage of complete records
- Number of records requiring manual review
- Risk classification accuracy against verified reviews
- User adoption and report usage

## 7. Scope Limitations

The MVP uses synthetic data and
illustrative risk rules.

It does not perform legal title verification,
actual market valuation or loan approval.