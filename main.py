#!/usr/bin/env python3

import requests
import json

ToolDefinitions = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the weather for a given location",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "The location to get the weather for"
                    },
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "multiply_numbers",
            "description": "Multiply two numbers",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "The first number to multiply"
                    },
                    "b": {
                        "type": "number",
                        "description": "The second number to multiply"
                    },
                },
                "required": ["a", "b"]
            }
        }
    }
]

def toolCall(tool_name, tool_arguments):
    toolResponse = "tool_call_response: "
    if tool_name == "get_weather":
        toolResponse += "Weather in " + tool_arguments["location"] + " is hot and humid"
    elif tool_name == "multiply_numbers":
        result = float(tool_arguments["a"]) * float(tool_arguments["b"])
        toolResponse += "The result of " + str(tool_arguments["a"]) + " * " + str(tool_arguments["b"]) + " is " + str(result)
    return toolResponse

def main():
    import sys

    # ANSI escape code for green color
    BLUE = '\033[94m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    RESET = '\033[0m'
    MODEL = 'gpt-oss:20b'

    print(f"{RED}Chat with Ollama {MODEL}{RESET}")

    context = ""
    for tool in ToolDefinitions:
        context = context + "\n" + json.dumps(tool)

    sendToolCallResponse = False
    toolCallResponse = ""

    while True:
        if not sendToolCallResponse:
            try:
                user_input = input(f"{BLUE}You : {RESET}")
            except (EOFError, KeyboardInterrupt):
                print(f"{GREEN}\nExiting...{RESET}")  # Move to next line on exit
                break

            if user_input.lower() == "exit":
                print(f"{GREEN}Exiting...{RESET}")
                break
        else:
            user_input = toolCallResponse

        context = context + "\n" + user_input

        sendToolCallResponse = False        

        print(f"2: {context}")

        response = requests.post(
            "http://localhost:11434/api/generate",
            json={"model": MODEL, "prompt": context, "think": False},
            stream=False
        )

        full_response = ""

        for line in response.iter_lines():
            if line:
                try:
                    responseJson = line.decode('utf-8').strip()
                    if responseJson:
                        responseJson = json.loads(responseJson)
                        #print(f"3: {responseJson}")
                        if responseJson.get("error"):
                            print(f"{RED}Error: {responseJson['error']}{RESET}")
                            break
                        if responseJson.get("response"):
                            #print(f"4: {responseJson}")
                            full_response += responseJson["response"]
                            #print(responseJson["response"], end="", flush=True)
                        if responseJson.get("tool_calls"):
                            full_response += str(responseJson["tool_calls"])
                            toolCallResponse = ""
                            for tool_call in responseJson['tool_calls']:
                                print(f"Function: {tool_call['function']['name']}")
                                print(f"Arguments: {tool_call['function']['arguments']}")
                                toolCallResponse += toolCall(tool_call['function']['name'], tool_call['function']['arguments'])
                                sendToolCallResponse = True
                        if responseJson.get("done"):
                            break
                except Exception as e:
                    print(f"Exception: {e}")
                    continue
        
        print(f"{GREEN}Ollama : {full_response}{RESET}")  # New line after response

        context = context + "\n" + full_response

if __name__ == "__main__":
    main()
