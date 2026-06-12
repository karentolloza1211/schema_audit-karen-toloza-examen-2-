from datetime import datetime
from tabulate import tabulate
import storage
import lottery_logic
import schema_audit

def show_menu():
    """
    Displays the user interface options in the console.
    """
    print("\n========================================")
    print("      VIRTUAL LOTTERY SYSTEM SIMULATOR   ")
    print("========================================")
    print("1. Buy Tickets (Manual or Automatic)")
    print("2. Run Current Lottery Draw")
    print("3. Run Automated Mass Simulation (e.g., 100 draws)")
    print("4. View Historical Game Records")
    print("5. Audit Schema")
    print("6. Exit")
    print("===========================================")

def main():
    # Load state from JSON storage file
    state = storage.load_data()
    
    # Config shortcuts
    min_val = state["loteria"]["rango_numeros"]["min"]
    max_val = state["loteria"]["rango_numeros"]["max"]
    qty = state["loteria"]["cantidad_numeros"]

    while True:
        show_menu()
        choice = input("Select an option (1-6): ").strip() # se le modifico la cantidad de opciones

        if choice == "1":
            # OPTION 1: BUY TICKETS
            state["boletos"] = [] # Reset active tickets for a new draw session
            try:
                num_tickets = int(input("How many tickets do you want to buy? "))
            except ValueError:
                print("Invalid input. Please enter an integer number.")
                continue

            mode = input("Choose mode - [M]anual numbers or [A]utomatic quick pick: ").strip().upper()

            for i in range(1, num_tickets + 1):
                print(f"\n--- Ticket #{i} ---")
                if mode == "M":
                    # Manual Input
                    while True:
                        try:
                            user_input = input(f"Enter {qty} numbers separated by spaces (between {min_val} and {max_val}): ")
                            # Convert string items into integers using a list comprehension
                            numbers = [int(x) for x in user_input.split()]
                            
                            # Validate numbers using our logic module
                            is_valid, message = lottery_logic.validate_numbers(numbers, min_val, max_val, qty)
                            if is_valid:
                                numbers.sort()
                                break
                            else:
                                print(f"Error: {message}")
                        except ValueError:
                            print("Error: Please write numbers only.")
                else:
                    # Automatic Input
                    numbers = lottery_logic.generate_numbers(min_val, max_val, qty)
                    print(f"Automatically generated numbers: {numbers}")

                # Append ticket dictionary to the state
                state["boletos"].append({
                    "id_boleto": i,
                    "numeros": numbers,
                    "aciertos": 0,
                    "premio": "Pending Draw"
                })
            
            storage.save_data(state)
            print(f"\nSuccessfully registered {num_tickets} ticket(s)!")

        elif choice == "2":
            # OPTION 2: RUN CURRENT DRAW
            if not state["boletos"]:
                print("Error: You must buy at least one ticket before running the draw.")
                continue

            print("\nDrawing the winning numbers...")
            winning_numbers = lottery_logic.generate_numbers(min_val, max_val, qty)
            current_date = datetime.now().strftime("%Y-%m-%d")

            # Update lottery configuration state
            state["loteria"]["fecha"] = current_date
            state["loteria"]["numeros_ganadores"] = winning_numbers

            # Evaluation metrics variables
            total_tickets = len(state["boletos"])
            winning_tickets_count = 0
            max_hits = 0
            highest_prize = "No Prize"

            # Prepare data row list for tabulate visual representation
            table_rows = []

            for ticket in state["boletos"]:
                hits, prize = lottery_logic.simulate_single_ticket(ticket["numeros"], winning_numbers)
                ticket["aciertos"] = hits
                ticket["premio"] = prize

                if hits >= 3:
                    winning_tickets_count += 1
                if hits > max_hits:
                    max_hits = hits
                    highest_prize = prize

                table_rows.append([ticket["id_boleto"], str(ticket["numeros"]), hits, prize])

            # Update results summary state
            state["resultados"] = {
                "total_boletos": total_tickets,
                "boletos_ganadores": winning_tickets_count,
                "mayor_aciertos": max_hits,
                "premio_mayor": highest_prize
            }

            # Move current game status to permanent history log before resetting active ticket interface
            history_entry = {
                "fecha": current_date,
                "numeros_ganadores": winning_numbers,
                "boletos": state["boletos"].copy()
            }
            state["historial_juegos"].append(history_entry)
            storage.save_data(state)

            # Display elegant results in console using tabulate
            print(f"\n=== DRAW RESULTS ({current_date}) ===")
            print(f"Winning Numbers: {winning_numbers}\n")
            print(tabulate(table_rows, headers=["Ticket ID", "Numbers Chosen", "Hits", "Prize Earned"], tablefmt="grid"))
            print(f"\nSummary: {winning_tickets_count}/{total_tickets} tickets won a prize. Max hits: {max_hits}.")

        elif choice == "3":
            # OPTION 3: MASS SIMULATION FOR STATISTICS
            try:
                sim_count = int(input("Enter number of draws to simulate (e.g., 100, 1000): "))
            except ValueError:
                print("Invalid format. Number required.")
                continue

            print(f"Simulating {sim_count} draws using a single standard quick pick ticket...")
            my_ticket = lottery_logic.generate_numbers(min_val, max_val, qty)
            
            # Dictionary tracker to count distribution of results
            stats_tracker = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0}

            for _ in range(sim_count):
                draw = lottery_logic.generate_numbers(min_val, max_val, qty)
                hits = len(set(my_ticket) & set(draw))
                stats_tracker[hits] += 1

            # Build statistical visualization matrix
            stats_table = []
            for hits_tier, frequency in stats_tracker.items():
                percentage = (frequency / sim_count) * 100
                prize_name = lottery_logic.determine_prize(hits_tier)
                stats_table.append([f"{hits_tier} Hits", frequency, f"{percentage:.4f}%", prize_name])

            print(f"\n=== STATISTICAL ANALYSIS FOR {sim_count} DRAWS ===")
            print(f"Your Constant Ticket Numbers: {my_ticket}")
            print(tabulate(stats_table, headers=["Outcome Tier", "Frequency Picked", "Probability Rate", "Prize Category"], tablefmt="fancy_grid"))

        elif choice == "4":
            # OPTION 4: HISTORICAL RECORDS
            if not state["historial_juegos"]:
                print("No past historical records found in storage.")
                continue

            print("\n================ PAST GAME HISTORY ================")
            for index, game in enumerate(state["historial_juegos"], 1):
                print(f"Game #{index} | Date: {game['fecha']} | Winners: {game['numeros_ganadores']}")
                for tk in game["boletos"]:
                    print(f"   -> Ticket ID {tk['id_boleto']}: {tk['numeros']} | Hits: {tk['aciertos']} -> {tk['premio']}")
                print("-" * 50)

        elif choice == "5": # se le añadio el auditar_ schema
            schema_audit.auditar_schema()
            
        elif choice == "6":
            print("Thank you for playing Virtual Lottery! Goodbye!")
            break
        else:
            print("Invalid selection. Try again.")

if __name__ == "__main__":
    main()