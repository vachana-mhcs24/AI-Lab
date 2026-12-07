A = input("Room A (Dirty/Clean): ").capitalize()
B = input("Room B (Dirty/Clean): ").capitalize()
position = input("Vacuum position (A/B): ").upper()

print("\nGoal: Both rooms must be CLEAN")

while A != "Clean" or B != "Clean":
    print("\nRoom A:", A, "| Room B:", B)
    print("Vacuum position:", position)

    if position == "A":
        if A != "Clean":
            A = "Clean"
            print("Action: SUCK - Room A cleaned")
        else:
            position = "B"
            print("Action: RIGHT - Move to Room B")
    else:
        if B != "Clean":
            B = "Clean"
            print("Action: SUCK - Room B cleaned")
        else:
            position = "A"
            print("Action: LEFT - Move to Room A")
