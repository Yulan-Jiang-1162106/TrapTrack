from traptrack import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True,port=9527)
    # app.run(host="0.0.0.0", port=6000, debug=True)