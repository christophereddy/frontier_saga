.PHONY: init run

# Launch the game inside the managed venv.
run: init
	uv run python main.py


# Bootstrap: install the pinned Python and create the venv with all deps.
init:
	uv sync
