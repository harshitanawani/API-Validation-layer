# API Validation Layer

A lightweight, dependency-free Python utility designed to clean, sanitize, and validate incoming API request data against a user-defined schema. 

This project acts as an "airport security checkpoint" for your application's backend—stopping malicious payloads and formatting errors before they ever touch your core logic.

## 🚀 Features

* **Data Sanitization (`clean_data`):** Automatically scrubs dangerous Python magic keys (like `__class__`, `__globals__`, etc.) to protect against prototype pollution or remote code execution attempts.
* **Deep Nested Validation:** Supports validating multi-layered data structures (e.g., objects inside lists, objects inside objects) with intuitive error breadcrumbs (like `user > address > street`).
* **Type & Rule Constraints:** Validates data types (strings, integers, booleans, lists, emails) along with specific rules such as `min_length`, `max_length`, `min/max` values, and regex patterns.
* **Interactive CLI Tester:** Includes a built-in terminal playground to test your data payloads against schemas on the fly.

## 📁 File Structure

* `simple_validator_updated.py` — The core validation and cleaning engine.
* `Report documentation.docx` — Project documentation and requirements.

## 🛠️ How to Run the Interactive Tester

You can test payloads interactively right from your terminal without writing any extra code.

1. Clone the repository and navigate into it:
   ```bash
   git clone [https://github.com/harshitanawani/API-Validation-layer.git](https://github.com/harshitanawani/API-Validation-layer.git)
   cd API-Validation-layer
