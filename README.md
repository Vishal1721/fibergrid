### Fibergrid Infrastructure pvt ltd

## First Customization — Automatic Material Estimation

## Overview

### The Problem
Calculating cable needs by hand for every network route takes too much time and often leads to mistakes. Simply tracking the total amount of cable needed doesn't show how much continuous cable is required for each individual route.

### The Solution
The network engineer maps out the network by creating **Network Nodes** (connection points) and **Network Links** (the routes between them) inside a single **Network Design**.


### Implementation

- Network Engineer clicks Generate Material Estimate.
- frm.call() triggers the server-side calculation.
- Network Links are fetched and cable quantities are grouped by item.
- The Material Estimate child table is automatically populated.
- before_submit() validates the latest estimate.
- Manager approves the design; on_submit() completes the Designing Task and updates the Project summary.
- Task validation prevents completion without design approval.


## Second Customization — Best-Fit Continuous Cable Allocation

### Continuous Cable Batch Selection

#### The Problem
While ERPNext tracks total cable stock and batches, it does not enforce picking a single, uninterrupted piece of cable. For a network route that requires one continuous length, joining smaller leftover cable pieces together is not acceptable.

#### The Solution
On an approved **Network Link**, the warehouse operator simply clicks **Issue Cable**. 

* **Smart batch matching:** The system checks available cable batches in the item's warehouse.
* **Minimal waste:** It automatically selects the smallest single batch that is long enough to cover the entire route without cutting or splicing.

### Implementation

-- get_batch_qty() retrieves available cable batch quantities.
- best_fit_batch() selects the smallest sufficient batch — O(n) time complexity.
- Network Link locking prevents duplicate Stock Entry creation.
- Batch locking prevents competing draft cable allocations through the custom API.
- The system automatically creates a draft Stock Entry.
- Socket.IO notifies operators and removes the Issue Cable button after transaction commit.
- The warehouse operator submits the Stock Entry, and ERPNext validates and updates the stock.