# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.The chat page exists as a separate UI,which then sends the request through,then gemini sends the reply back. The calling happens through call-gemini function,and then the message is sent back to handler.py,to check for things such as 3 tries have failed(raising GEMINI API ERROR). This separation of responsibility is done for achieiving high cohesion,by assigning specific responsibilities to each part. I would'nt add an extra processing inside handler for empty responses,since gemini token counts have to be sent back as they are.MCP was used to implement the tools,to provide a common way for different applications(here as a good practice only) to interact witht the same set of tools. Tools implemented were: search_handbook from module 2 and get claims from csv from module 3a.  Adding the architectural idea that the AI model itself writes queries and addresses a common tool for all queries need not be used here,as this is a transactional application. Guardrails would be added separately . The agent loop was  implemented using a langgraph(for routing and return cycles),and guardrails such as: maximum 4 AI calls per message, an employee can only access claims  with their own ID,the message is scanned and ID is extracted using Regex ,and then the guardrail rejects the message even before the call.   
2. The reply on the UI comes along with citations to the rules which the AI has used to give the answer. These citations are ran through verifiers to make sure they actually are present in the corpus,and thus the trust can be built by user's own verification by checking out the citations in the corpus.
3.Module 3a: The tool only looks at the request context(metadata about the user),and decides if the user exists,it does not look at the message id mentioned. That way,an employee user can get their own information only,thus even if the message does not include an ID,the output is still generated.If the user does not exist in the request context as well,then a ValueError is raised. 
The agent is not allowed to execute at all in the situation where the employee asks claims for a different ID than their own(using the guardrail),and the agent is allowed only 4 calls per message.Gemini model decides how many records of claims have to be put in the response,the tool simply returns all the claims for a valid user ID.
4.The retry decorator collects the RuntimeError exception,and uses exponential backoff for waiting times(1s,2s,4s). After the third retry failure,the retry decorator raises a RetryError,which is then handled by handler.py,and converted into a user friendly message to be sent to the UI. Did not work on WiFi,as Gemini rejects it,works on Mobile Hotspot.
5.Data such as the question itself is sent to the model,the keys are never exposed to the AI agent or the model,they are kept secret in .env ,currently,the answer sent is the same for all employees,the hash does not include ID of the employee. The asker id is never taken from the message,nor passed to the model. It is only passed to the tool from the metadata of the request. The data passed is the entire function signature and docstring,along with the actual question. This happens in the first call,in second call,the json output from the database is passed to the model to construct a message using the data.
6. For the handbook search,embeddings are stored in the form of vectors,which are then retrieved(top 5,without threshold). The rule ID check uses a set,as a set provides O(1) lookup to see if the stated rule exists in the actual rulebook list formed by iterator.A graph (langgraph library) is used to implement the agentic loop and routing with states and edges.Furthermore,the guardrail for ID in message uses a pattern matcher(implemented) with regex for IDs to identify all IDs mentioned in the message.
7.81 tokens,and duration took lesser than 4 seconds.
For module 2: The overall latency was 5.3s , the searching handbook step gave 5 passages with best cosine rule score as 0.71 . Total 861 tokens were used,a total of one AI call.    
8.Built the gemini-call function(implemented),left the other things as they were. Performed unit and integration tests.Along with a final live-call test. Built the three functions: split_into_rules(text) in build_index.py , search(question) in handbook_search.py , found_rule_ids(reply,passages) in handbook_search.py ,along with pytest-anyio addition to pyproject.toml . Rest content in module 2 was left as is(including locked testing module). All recommendations were correct. Tag -> Module 2: answers from the handbook was also added. Built the tool function(MCP) for get claims of an employee. Tag = module 3a. The server.py with search_handbook ,mcp_runtime.py file ,test_module3a.py,expense claims and user information csv files.  I rejected the recommedation of sorting by submission date,and instead used the expense date for sorting the tool's json answer records. Built the Langgraph StateGraph using states and edges in the agent.py
file. Built the guardrails for employee ID matching, in guard.py .Maximum AI calls guardrail is also built.Related Tag is Module 3b.Given for module 3bwas: mcp_runtime.py,model_tools.py ,call_model.py,handler.py,test_module3b.py . One recommendation I rejected from Kiro was used regex with the pattern using fixed size of 4 digits for employee ID,and allowed it to be 3-4 digits as whole words instead,to allow for more easier usability.