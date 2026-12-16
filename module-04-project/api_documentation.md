For this project, I explored three public API interfaces from the starter. I wanted to understand how different services organize their resources, return JSON, handle errors, and expose information in HTTP headers.
API 1 — JSONPlaceholder
- Base URL: https://jsonplaceholder.typicode.com
- Authentication: None.
- Documentation: https://jsonplaceholder.typicode.com/guide/
Method and path	Description	Example response shape (selected fields)	Observed result
GET /users	Retrieve users	"[{""id"": 1, ""name"": ""Leanne Graham"", ""email"": ""...""}]"	200, 10 users
GET /users/1	Retrieve a specific user	"{""id"": 1, ""name"": ""Leanne Graham"", ""address"": {""city"": ""Gwenborough""}}"	200
GET /posts?userId=3	Filter posts by user ID	"[{""userId"": 3, ""id"": 21, ""title"": ""..."", ""body"": ""...""}]"	200, 10 posts
GET /users/1/posts	Retrieve a nested collection	"[{""userId"": 1, ""id"": 1, ""title"": ""...""}]"	200, 10 posts
POST /posts	Create a simulated post	"{""id"": 101, ""userId"": 1, ""title"": ""Module 4 API project"", ""body"": ""...""}"	201
Content-Type was application/json; charset=utf-8. The response included X-RateLimit-Limit, X-RateLimit-Remaining and X-RateLimit-Reset. The observed limit header was 3600000, with remaining values varying between calls. I did not try to exhaust the limit or infer its time window from a single header.

What surprised me: The POST response returned 201 Created with ID 101 even though JSONPlaceholder simulates writes. I learned to distinguish a successful response from persistent storage. The nested posts endpoint and the userId query parameter are two useful ways to access related data.
API 2 — PokeAPI
- Base URL: https://pokeapi.co/api/v2/
- Authentication: None.
- Documentation: https://pokeapi.co/docs/v2
Method and path	Description	Example response shape (selected fields)	Observed result
GET /pokemon/25/	Retrieve Pikachu	"{""id"": 25, ""name"": ""pikachu"", ""height"": 4, ""weight"": 60, ""types"": [...], ""abilities"": [...]}"	200
GET /type/13/	Follow the electric type URL from the Pokémon data	"{""name"": ""electric"", ""pokemon"": [{""slot"": 1, ""pokemon"": {""name"": ""pikachu"", ""url"": ""...""}}]}"	200
GET /pokemon/?limit=3	Retrieve a paginated collection	"{""count"": 1351, ""next"": ""..."", ""previous"": null, ""results"": [{""name"": ""bulbasaur"", ""url"": ""...""}]}"	200, 3 records on first page
GET /pokemon/not-a-real-pokemon/	Test nonexistent resource	Error JSON or text body	404 Not Found, handled
Pikachu's abilities included static and lightning-rod. Its height was 4 decimeters and weight 60 hectograms, converted to 0.4 meters and 6 kilograms in the output. The first electric-type names returned were Pikachu, Raichu, Magnemite, Magneton and Voltorb.

No rate-limit headers were observed on the successful PokeAPI requests. The script makes a small number of requests and uses a timeout.

What surprised me: The Pokémon response includes URLs for related resources. I could follow the link from the type field to get a list of Pokémon with that type. This helped me understand nested JSON and relationships between API resources.
API 3 — REST Countries (legacy interface)
- Base URL tested: https://restcountries.com/v3.1
- Authentication: None was supplied, as specified by the starter.
- Documentation: https://restcountries.com/
- Live observation: The v3.1 requests redirected to a legacy JSON endpoint. All returned HTTP 200 but contained an application error announcing version deprecation. The program identifies this response and continues.
Method and path	Intended use	Actual response shape
GET /name/japan	Find a country by name	"{""success"": false, ""data"": null, ""errors"": [{""code"": ""countries.version_deprecated"", ""message"": ""...""}]}"
GET /region/asia?fields=name	List names of countries in Asia	Same deprecation response
GET /name/not-a-real-country-xyz	Check behavior for an invalid country name	Same deprecation response
The intended successful v3.1 shapes would have been lists of country objects with nested name fields. I did not receive actual country records, so I did not report a country count or a population as observed data. No rate-limit headers were observed on these responses.

What surprised me: A 200 status alone does not guarantee that the data I need is available. The returned JSON may describe an application-level error. This was a real example of why an API client should check both the HTTP status and the response structure. I kept the original requested endpoints in the explorer and printed the actual error.
Reliability and run instructions
- The explorer prints the method, full URI, status code/reason, content type, available rate-limit headers and useful data.
- Exceptions for HTTP failures, connection errors, invalid JSON and unexpected fields are handled per call. Other requests can continue.
- The full run makes twelve requests across three API interfaces. JSONPlaceholder and PokeAPI return useful data, and the legacy country interface demonstrates a graceful failure.
- For a short presentation demo, run only the filtered posts call.
python -m pip install -r requirements.txt
python api_explorer.py
python api_explorer.py --demo
Takeaways
My biggest takeaway was that reading documentation helps me know what to request, but testing the response helps me find out what actually happens. I also learned why checking status codes, response fields, and headers is important when building reliable applications that depend on outside services.