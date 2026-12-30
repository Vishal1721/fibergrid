### Fibergrid Infrastructure pvt ltd

## First Customization — Automatic Material Estimation

## Overview

### The Problem
Calculating cable needs by hand for every network route takes too much time and often leads to mistakes. Simply tracking the total amount of cable needed doesn't show how much continuous cable is required for each individual route.

### The Solution
The network engineer maps out the network by creating **Network Nodes** (connection points) and **Network Links** (the routes between them) inside a single **Network Design**.


### Implementation

- Network Engineer clicks **Generate Material Estimate** on a saved draft Network Design.
- The client script calls the document controller using `frm.call()`.
- `get_project_links()` retrieves the relevant links in one query; `calculate_materials()` aggregates quantities by item.
- The Material Estimate Item child table is rebuilt without duplicating rows.
- `before_submit()` compares the stored estimate with the latest item totals, link count and total length. A mismatch blocks approval.
- The authorized manager submits the Network Design. `on_submit()` completes the linked Designing Task and updates the Project summary.
- A Task validation hook prevents manual completion of the designing task without a submitted Network Design.


## Second Customization — Best-Fit Continuous Cable Allocation

### Continuous Cable Batch Selection

#### The Problem
While ERPNext tracks total cable stock and batches, it does not enforce picking a single, uninterrupted piece of cable. For a network route that requires one continuous length, joining smaller leftover cable pieces together is not acceptable.

#### The Solution
On an approved **Network Link**, the warehouse operator simply clicks **Issue Cable**. 

* **Smart batch matching:** The system checks available cable batches in the item's warehouse.
* **Minimal waste:** It automatically selects the smallest single batch that is long enough to cover the entire route without cutting or splicing.

### Implementation

- `get_batch_qty()` retrieves batch quantities from ERPNext.
- `select_best_batch()` uses a single-pass search: O(n) time and O(1) auxiliary search space, excluding the fetched batch list.
- A Network Link row lock helps prevent simultaneous duplicate issue creation for the same link.
- A Batch row lock and a locking check for existing draft Stock Entry Detail rows protect against competing allocations through the custom API.
- The system creates a draft standard ERPNext Stock Entry with the project, Network Link, warehouse, item, batch and quantity references.
- `frappe.publish_realtime()` sends the `cable_allocated` event after the database transaction commits. A client listener can notify operators viewing the same link and remove the generation button.
- The warehouse operator verifies and submits the Stock Entry. ERPNext performs its standard stock validation and stock posting on submission.