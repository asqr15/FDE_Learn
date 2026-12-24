import asyncio
import queue
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
import requests

url = "https://httpbin.org"


class kitchen:
    def __init__(self):
        self.print_lock = threading.Lock()
        # CHANGE 1: Removed duplicate `self.recipe_list = self.recipe_list =`
        self.recipe_list = {
            "Coffee": {"equipment": "coffee_machine", "prep_time": 2},
            "Milk": {"equipment": "coffee_machine", "prep_time": 2},
            "Boiled egg": {"equipment": "egg_boiler", "prep_time": 5},
            "Bread": {"equipment": "toaster", "prep_time": 2},
            "Sandwich": {"equipment": "toaster", "prep_time": 3},
            "Pizza": {"equipment": "oven", "prep_time": 8},
            "Roti": {"equipment": "oven", "prep_time": 3},
            "Fried Chicken": {"equipment": "gas_stove", "prep_time": 7},
            "Espresso": {"equipment": "coffee_machine", "prep_time": 1},
            "Poached Egg": {"equipment": "egg_boiler", "prep_time": 4},
            "Bagel": {"equipment": "toaster", "prep_time": 2},
            "Garlic Bread": {"equipment": "oven", "prep_time": 4},
            "Lasagna": {"equipment": "oven", "prep_time": 9},
            "Pasta": {"equipment": "gas_stove", "prep_time": 6},
            "Omelette": {"equipment": "gas_stove", "prep_time": 3},
            "Soup": {"equipment": "gas_stove", "prep_time": 5},
            "Smoothie": {"equipment": "blender", "prep_time": 2},
            "Milkshake": {"equipment": "blender", "prep_time": 2},
            "French Fries": {"equipment": "air_fryer", "prep_time": 6},
            "Samosa": {"equipment": "air_fryer", "prep_time": 5},
            "Steamed Rice": {"equipment": "rice_cooker", "prep_time": 7},
            "Biryani": {"equipment": "rice_cooker", "prep_time": 9},
            "Popcorn": {"equipment": "microwave", "prep_time": 3},
            "Mug Cake": {"equipment": "microwave", "prep_time": 2},
            "Waffles": {"equipment": "waffle_maker", "prep_time": 4},
            "Tea": {"equipment": "electric_kettle", "prep_time": 2},
            "Maggi": {"equipment": "induction", "prep_time": 3},
            "Dal": {"equipment": "induction", "prep_time": 6},
            "Khichdi": {"equipment": "induction", "prep_time": 6},
            "Upma": {"equipment": "induction", "prep_time": 4},
            "Poha": {"equipment": "induction", "prep_time": 3},
            "Pan-Seared Paneer": {"equipment": "induction", "prep_time": 5},
        }

        self.equipment_slots = {
            "coffee_machine": 2,
            "egg_boiler": 1,
            "toaster": 2,
            "oven": 1,
            "gas_stove": 3,
            "blender": 1,
            "air_fryer": 1,
            "rice_cooker": 2,
            "microwave": 1,
            "waffle_maker": 1,
            "electric_kettle": 2,
            "induction": 2,
        }

    def log(self, start_time, message):
        # CHANGE 2: Removed `self.start_time = ...` and `self.message = ...` so threads don't overwrite each other
        thread_name = threading.current_thread().name
        with self.print_lock:
            print(f"{time.perf_counter() - start_time:4.2f}S [{thread_name}] - {message}")

    async def get_orders(self, order_queue, start_time, no_of_orders, no_of_chef):
        # CHANGE 3: Used local variables + self.log() so prints stay thread-safe
        for _ in range(no_of_orders):
            await asyncio.sleep(0.5)
            received_order = random.choice(list(self.recipe_list.keys()))
            self.log(start_time, f"Order Received: {received_order}")
            order_queue.put(received_order)

        # CHANGE 4: Removed the extra `order_queue.put(None)` above this loop so exactly `no_of_chef` pills are sent
        for _ in range(no_of_chef):
            order_queue.put(None)

    # CHANGE 5: Split dish cooking into its own async task so a chef can multitask multiple dishes
    async def cook_dish(self, item, order_queue, start_time, chef_id, semaphores, chef_share_equipments, chef_hands):
        try:
            recipe = self.recipe_list[item]
            equipment = recipe["equipment"]
            prep_time = recipe["prep_time"]
            semaphore = semaphores[equipment]

            self.log(start_time, f"Chef {chef_id} waiting for [{equipment}] Slot ({item})")

            # CHANGE 6: Acquire threading.Semaphore via to_thread if shared, or asyncio.Semaphore if private
            if chef_share_equipments:
                await asyncio.to_thread(semaphore.acquire)
            else:
                await semaphore.acquire()

            try:
                self.log(start_time, f"Chef {chef_id} started {item} on [{equipment}] ({prep_time}s)")
                # CHANGE 7: Wrapped blocking `requests.get` in `asyncio.to_thread` so the event loop doesn't freeze
                await asyncio.to_thread(requests.get, f"{url}/delay/{prep_time}", timeout=15)
                self.log(start_time, f"Chef {chef_id} completed {item}")
            finally:
                semaphore.release()
        finally:
            chef_hands.release()
            order_queue.task_done()

    async def run_kitchen(self, order_queue, start_time, chef_id, chef_share_equipments, shared_semaphores=None):
        # CHANGE 8: Created equipment semaphores ONCE before the loop (removed `exec()` and fixed dict comprehension)
        if chef_share_equipments:
            semaphores = shared_semaphores
        else:
            semaphores = {}  # 1. Start with an empty dictionary for this chef
            for equipment, count in self.equipment_slots.items():
                # 2. Add each equipment and its asyncio.Semaphore one by one
                semaphores[equipment] = asyncio.Semaphore(count)

        # CHANGE 9: Added a 3-task limit per chef so Chef 1 doesn't grab all tickets before Chef 2 gets any
        chef_hands = asyncio.Semaphore(3)
        active_tasks = []

        while True:
            await chef_hands.acquire()
            # CHANGE 10: Removed `await` from `queue.Queue.get()` and ran it in `to_thread`
            item = await asyncio.to_thread(order_queue.get)

            if item is None:
                chef_hands.release()
                order_queue.task_done()
                break

            task = asyncio.create_task(
                self.cook_dish(item, order_queue, start_time, chef_id, semaphores, chef_share_equipments, chef_hands)
            )
            active_tasks.append(task)

        # Wait for all in-progress dishes by this chef to finish before ending shift
        await asyncio.gather(*active_tasks)
        self.log(start_time, f"Chef {chef_id} finished all orders and clocked out")

    # CHANGE 11: Added a synchronous entry wrapper because `ThreadPoolExecutor` cannot run `async def` directly
    def start_chef_thread(self, order_queue, start_time, chef_id, chef_share_equipments, shared_semaphores=None):
        asyncio.run(
            self.run_kitchen(order_queue, start_time, chef_id, chef_share_equipments, shared_semaphores)
        )


# CHANGE 12: Moved `main()` outside the class, started chefs concurrently with `get_orders`, and added entry point
def run_chefs_in_pool(kitchen01, order_queue, start_time, no_of_chef, chef_share_equipments, shared_semaphores):
    with ThreadPoolExecutor(max_workers=no_of_chef, thread_name_prefix="kitchen") as executor:
        for chef in range(no_of_chef):
            executor.submit(
                kitchen01.start_chef_thread,
                order_queue,
                start_time,
                chef + 1,
                chef_share_equipments,
                shared_semaphores,
            )


async def main():
    start_time = time.perf_counter()
    kitchen01 = kitchen()
    order_queue = queue.Queue()
    no_of_chef = 2
    no_of_orders = 10
    chef_share_equipments = False

    if chef_share_equipments:
        shared_semaphores = {}

        for equipment, count in kitchen01.equipment_slots.items():
            shared_semaphores[equipment] = threading.Semaphore(count)
    else:
        shared_semaphores = None



    # Start chef threads AND order intake at the exact same time
    await asyncio.gather(
        kitchen01.get_orders(order_queue, start_time, no_of_orders, no_of_chef),
        asyncio.to_thread(
            run_chefs_in_pool,
            kitchen01,
            order_queue,
            start_time,
            no_of_chef,
            chef_share_equipments,
            shared_semaphores,
        ),
    )
    kitchen01.log(start_time, "All orders completed!")


if __name__ == "__main__":
    asyncio.run(main())
