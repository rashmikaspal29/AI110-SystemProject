# test_pawpal.py
# Automated test script for PawPal+
# Run with: python test_pawpal.py

from pawpal_system import Owner, Pet, Task, Scheduler
from pawpal_ai import search_facts

passed = 0
failed = 0


def test(name, result, expected=True):
    """Check if result equals expected and print pass/fail."""
    global passed, failed
    if result == expected:
        print(f"  PASS: {name}")
        passed += 1
    else:
        print(f"  FAIL: {name}  (got {result}, expected {expected})")
        failed += 1


# ---------------------------------------------------------------
# Section 1: Core system tests (no API key needed)
# ---------------------------------------------------------------
print("=== Core System Tests ===")

# Test 1 – Create a task and check its properties
t1 = Task("Walk", "Morning walk", "08:00", "daily", "high", 30)
test("Task name is correct", t1.getName() == "Walk")
test("Task time is correct", t1.getTime() == "08:00")
test("Task priority is correct", t1.getPriority() == "high")
test("Task starts not completed", t1.isCompleted() == False)

# Test 2 – Mark a task complete and check recurrence
t2 = Task("Feed", "Feed Buddy", "09:00", "daily", "medium", 10, date="2024-01-01")
next_task = t2.mark_complete()
test("Task is marked complete", t2.isCompleted() == True)
test("Recurring task creates next occurrence", next_task is not None)
test("Next occurrence date is correct", next_task.date == "2024-01-02")

# Test 3 – Add tasks to a pet
pet = Pet("Buddy", 3, "dog")
pet.addTask(Task("Walk", "", "08:00", "daily", "high", 30))
pet.addTask(Task("Feed", "", "18:00", "daily", "medium", 10))
test("Pet has 2 tasks", len(pet.getTasks()) == 2)

# Test 4 – Scheduler sorts by priority (high first)
owner = Owner("Rashmi", "rashmi@email.com", "123")
p = Pet("Max", 2, "dog")
p.addTask(Task("Low task", "", "09:00", "daily", "low", 10))
p.addTask(Task("High task", "", "10:00", "daily", "high", 20))
owner.addPet(p)
s = Scheduler(owner)
sorted_tasks = s.generateSchedule()
test("High priority task appears first", sorted_tasks[0].getPriority() == "high")

# Test 5 – Conflict detection catches same-time tasks
owner2 = Owner("Test", "", "")
p2 = Pet("Luna", 1, "cat")
p2.addTask(Task("Task A", "", "08:00", "daily", "high", 10))
p2.addTask(Task("Task B", "", "08:00", "daily", "low", 10))
owner2.addPet(p2)
s2 = Scheduler(owner2)
test("Conflict detected for same-time tasks", len(s2.detect_conflicts()) > 0)

# Test 6 – No false conflict when tasks are at different times
owner3 = Owner("Test", "", "")
p3 = Pet("Rex", 4, "dog")
p3.addTask(Task("Task A", "", "08:00", "daily", "high", 10))
p3.addTask(Task("Task B", "", "09:00", "daily", "low", 10))
owner3.addPet(p3)
s3 = Scheduler(owner3)
test("No conflict for different-time tasks", len(s3.detect_conflicts()) == 0)

# Test 7 – Filter tasks by completion status
owner4 = Owner("Test", "", "")
p4 = Pet("Coco", 5, "cat")
done_task = Task("Done task", "", "08:00", "daily", "high", 10, date="2024-01-01")
done_task.mark_complete()
p4.addTask(done_task)
p4.addTask(Task("Pending task", "", "09:00", "daily", "low", 10))
owner4.addPet(p4)
s4 = Scheduler(owner4)
pending = s4.filter_tasks(completed=False)
done = s4.filter_tasks(completed=True)
test("Filters pending tasks correctly", len(pending) == 1)
test("Filters done tasks correctly", len(done) == 1)

# ---------------------------------------------------------------
# Section 2: AI module tests (no API key needed — testing search only)
# ---------------------------------------------------------------
print("\n=== AI Module Tests (RAG search — no API key needed) ===")

# Test 8 – RAG finds relevant facts for a dog exercise question
results = search_facts("dog exercise walk")
test("RAG finds facts for 'dog exercise walk'", len(results) > 0)

# Test 9 – RAG finds cat feeding facts
results2 = search_facts("cat feeding food")
test("RAG finds facts for 'cat feeding food'", len(results2) > 0)

# Test 10 – RAG returns nothing for a completely unrelated question
results3 = search_facts("xyzabc nonsense qwerty")
test("RAG returns empty list for nonsense query", len(results3) == 0)

# Test 11 – RAG returns at most 3 results
results4 = search_facts("dog cat pet")  # broad query — might match many
test("RAG returns 3 or fewer results", len(results4) <= 3)

# ---------------------------------------------------------------
# Summary
# ---------------------------------------------------------------
total = passed + failed
print(f"\n=== Summary ===")
print(f"Passed: {passed} / {total}")
print(f"Failed: {failed} / {total}")

if failed == 0:
    print("All tests passed!")
else:
    print(f"{failed} test(s) failed — see details above.")

print(
    "\nNote: The AI chat function (ask_pawpal) is not tested here because it "
    "requires a GROQ_API_KEY. Manual testing showed the AI correctly "
    "used retrieved facts to answer questions about dog feeding, cat grooming, "
    "and pet exercise. RAG-grounded answers were noticeably better "
    "than asking the AI without any context."
)
