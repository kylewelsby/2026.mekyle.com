## ADDED Requirements

### Requirement: Current Footer Year

The site SHALL show the current calendar year in the footer without a manual deploy.

#### Scenario: New year starts
- **WHEN** the scheduled workflow runs and the deployed footer shows an earlier year
- **THEN** the workflow commits a new `security.txt` expiry to `main`
- **AND** Cloudflare Pages rebuilds the site with the current year

#### Scenario: Deploy fails
- **WHEN** the rebuild fails and the deployed site stays stale
- **THEN** the next scheduled run starts another rebuild

#### Scenario: Site is current
- **WHEN** the deployed footer year is current and `security.txt` expires in more than 45 days
- **THEN** the workflow makes no commit

### Requirement: Security Contact File

The site SHALL serve `/.well-known/security.txt` with an `Expires` date less than a year ahead.

#### Scenario: Expiry is close
- **WHEN** the deployed `security.txt` expires within 45 days
- **THEN** the workflow commits an `Expires` date 364 days ahead
