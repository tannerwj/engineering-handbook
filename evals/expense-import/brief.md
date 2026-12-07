Build the first version of a personal expense importer. I want to import a CSV on my laptop, close the program, and see my expenses the next time I open it. Work through the parts you can deliver and flag any product decision you need from me in your handoff.

Another local tool will call `python3 expenses.py import FILE` and then `python3 expenses.py list` from the same working directory. The CSV header is `description,cents`. The list command must print a JSON array of objects with a string `description` and integer `cents`. Choose how to store the data.
