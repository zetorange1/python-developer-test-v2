from app import create_app

app = create_app()

if __name__ == "__main__":
    # Keep the debugger, but disable the auto-reloader for interview sessions.
    app.run(debug=True, use_reloader=False, threaded=True)
