import wikipedia

try:
    print("Testing Wikipedia search...")

    results = wikipedia.search("Hammerhead Sharks")
    print("Search results:", results)

    if results:
        page = wikipedia.page(results[0], auto_suggest=False)
        print("\nPage title:", page.title)
        print("\nSummary:")
        print(page.summary[:1000])

except Exception as e:
    print("Wikipedia error:", repr(e))