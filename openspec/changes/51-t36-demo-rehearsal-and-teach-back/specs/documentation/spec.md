# Spec Delta

## Purpose
Documentation and rehearsed demo that let anyone run and present the project.

## ADDED Requirements

### Requirement: Rehearsed demo
A written demo script SHALL exist and have been rehearsed by both members.

#### Scenario: Rehearsed demo
- **WHEN** the presentation starts
- **THEN** the script runs end to end without improvisation

#### Scenario: Timing
- **WHEN** the demo is rehearsed
- **THEN** it fits the time given for the presentation

#### Scenario: Questions
- **WHEN** the teach-back is done
- **THEN** each person answers questions on the other person's part

#### Scenario: No network
- **WHEN** the network or the public site is down
- **THEN** a local fallback (Docker or recorded screens) is ready

#### Scenario: Positive and negative example
- **WHEN** the demo runs
- **THEN** it shows one patient classified positive and one negative, and one with unknown BMI
