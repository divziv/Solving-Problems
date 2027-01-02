# Watermelon

## Problem Understanding

The problem focuses on dividing the weight of the watermelon in two parts, each weighing even number of kilos. 
The two parts may or may not be equal, but have to be positive.
The task is to determie whether the division of weight, given these conditions, is possible.

## Key Observation

The main observation is that the weight must be even and greater than two.

## Approach

1. Read the input - watermelon weight _w_.
2. Check whether the weight is greater than 2.
3. Check whether the weight is even/divisible by 2.
4. If both conditions (2) and (3) are satisfied, then print YES.
5. Else, print NO.

## Dry Run

Example 1:
    w = 8
    w > 2 is True
    w % 2 == 0 is True
    Since both of the conditions are satisified, the weight can be divided into two parts, weighing even number of kilos.

    Valid division: 2 + 6, 4 + 4

Example 2:
    w = 2
    w > 2 is False
    w % 2 == 0 is True
    Since both of the conditions are not satisified, it is not possible.

## Complexity Analysis

- Time Complexity: O(1)
- Space Complexity: O(1)

## Edge Cases

Weights w = 1, w = 2