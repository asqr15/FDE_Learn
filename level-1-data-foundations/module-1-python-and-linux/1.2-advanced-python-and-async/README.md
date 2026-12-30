# 1.2-advanced-python-and-async

# 1.2-python

Capstone work for **fde-capstone-aakash-raj** — 1.2-python

## Overview
A hybrid concurrent kitchen order simulation built in Python using `asyncio` and `ThreadPoolExecutor`. The `kitchen` system simulates real-time order intake alongside multi-chef parallel cooking, managing limited kitchen equipment slots across threads and event loops while simulating cooking durations via delayed HTTP requests to [httpbin.org](https://httpbin.org "httpbin.org").

## Features
- **Hybrid Concurrency (`asyncio` + `ThreadPoolExecutor`):** Runs incoming order generation concurrently with a pool of worker chef threads, each running its own `asyncio` event loop.
- **Thread-Safe Order Queue (`queue.Queue`):** Safely streams incoming orders from the main event loop to multiple chef threads and signals clean shutdown using poison-pill (`None`) sentinels.
- **Flexible Equipment Sharing (`chef_share_equipments`):**
  - `True`: Uses `threading.Semaphore` so all chefs compete for a single shared pool of kitchen appliances.
  - `False`: Uses per-chef `asyncio.Semaphore` instances so each chef operates their own dedicated station.
- **Per-Chef Multitasking Cap (`chef_hands`):** Limits each chef to 3 concurrent dishes via `asyncio.Semaphore(3)` so work distributes fairly across chefs.
- **Non-Blocking I/O Offloading:** Wraps blocking `requests.get` calls and `queue.Queue.get()` operations in `asyncio.to_thread()` to prevent event loop stalls.
- **Thread-Safe Logging:** Uses `threading.Lock()` with timestamps and worker thread names so concurrent console logs never interleave.

## Project Structure
```text
1.2-python/
├── README.md
└── kitchen_simulation.py   # Hybrid asyncio + ThreadPoolExecutor simulation script
```

## Prerequisites
- Python 3.9+
- `requests`

Install dependencies:
```bash
pip install requests
```

## How to Update Configuration & Menu
You can customize the simulation directly inside `kitchen.__init__` and `main()`:

1. **Add or Modify Recipes (`self.recipe_list`)**
   Map each dish name to an equipment key and preparation time (in seconds):
   ```python
   self.recipe_list = {
       "Coffee": {"equipment": "coffee_machine", "prep_time": 2},
       "New Dish": {"equipment": "oven", "prep_time": 5},
   }
   ```

2. **Adjust Appliance Capacity (`self.equipment_slots`)**
   Set how many parallel slots exist for each appliance:
   ```python
   self.equipment_slots = {
       "coffee_machine": 2,
       "oven": 1,
   }
   ```

3. **Tune Simulation Parameters (`main()`)**
   Update the simulation variables in `main()` to test different workloads:
   ```python
   no_of_chef = 2                 # Number of worker chef threads
   no_of_orders = 10              # Total orders generated before shift ends
   chef_share_equipments = False  # True = shared kitchen equipment, False = private per chef
   ```

## How to Run
1. **Install Dependencies**
   ```bash
   pip install requests
   ```

2. **Execute the Script**
   Run the script from your project directory:
   ```bash
   python kitchen_simulation.py
   ```

3. **Sample Output**
   ```text
   0.50S [MainThread] - Order Received: Maggi
   0.51S [kitchen_0] - Chef 1 waiting for [induction] Slot (Maggi)
   0.51S [kitchen_0] - Chef 1 started Maggi on [induction] (3s)
   3.85S [kitchen_0] - Chef 1 completed Maggi
   ...
   15.20S [MainThread] - All orders completed!
   ```

## Notes
- **External Rate Limits:** Cooking delays call `https://httpbin.org{prep_time}`. Keep `no_of_orders` and `no_of_chef` moderate, as [httpbin.org](https://httpbin.org "httpbin.org") enforces rate limits (~17 requests/sec per IP) and may return `429 Too Many Requests` under heavy bursts.
- **Clean Shutdown:** `get_orders()` places one `None` sentinel per chef into `order_queue`, ensuring every chef finishes active `asyncio` tasks via `asyncio.gather(*active_tasks)` before clocking out.


## Tasks
- [X] Complete assignment
- [X] Add notes
- [X] Submit for review
