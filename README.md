### Fibergrid Infrastructure pvt ltd

## Overview

## First Customization - Material Estimation

### Problem

Manually calculating the cable required for each network route takes
time and may lead to errors.

### Solution

The Network Engineer creates Network Nodes and Network Links under a
Network Design. The system calculates the material requirement based
on the cable item and length of each link.

### Implementation

- Network Engineer clicks **Generate Material Estimate**.
- `frm.call()` triggers the server-side calculation.
- Cable quantities are grouped by item using the Network Links.
- The Material Estimate child table is populated automatically.
- `before_submit()` validates the estimate.
- `on_submit()` completes the Designing Task and updates the Project summary.
- Task validation prevents completion without design approval.

## Second Customization - Best-Fit Cable Allocation

### Problem

ERPNext maintains cable stock and batch quantities, but FiberGrid
requires a single continuous cable for each network route. Combining
smaller batches cannot meet this requirement.

### Solution

The warehouse operator clicks **Issue Cable** on the Network Link.
The system selects the smallest available batch that is long enough
for the route.

### Implementation

- `get_batch_qty()` retrieves available batch quantities.
- `best_fit_batch()` selects the smallest sufficient batch in O(n) time.
- Network Link locking helps prevent duplicate Stock Entry creation.
- Batch locking protects against competing draft allocations through the custom API.
- A draft Stock Entry is created with the selected batch.
- Socket.IO notifies operators viewing the link after the transaction commits.
- The warehouse operator submits the Stock Entry, and ERPNext validates
  and updates the stock.