# Protocol for Vectrix

A request is sent to the server in the form of a JSON object


# ping

{
    "task": "ping"
}

returns 

{
    "status" : "ok,
    "result": "pong",
    "timestamp": 0000
}

# reset

flushes the cache and reloads the core database vectors

{
    "task": "reset"
}

returns

{
    "status" : "ok"
}

# img_path

loads an image from a path and returns the matched encodings

{
    "task": "img_path",
    "img_path": "d:/images/face.jpg"
}

returns


{
    "matches": 
        [{"id": "0d44f57c624d5c12a5af9fa283831903d087c93afcf1cd6c34cd20d1a217508a", 
            "distance": 0.0845, 
            "probability": 1.0, 
            "name": "Katie Stephens", 
            "image_url": "https://aserver.xxx", 
            "image_base64": "/9j/4AAQ..."
        }
        ...
        ]
}'



# img_base64

decodes an image from the provided base64 data and returns the matched encodings

{
    "task": "img_base64",
    "img_base64": "/9j/4AAQ..."
}

outputs

see img_path


# optional parameters

# top_n

returns only the n closest matching encodings.
if omitted, MAX_RESULTS are returned, default: 5

{
    "task": "img_base64",
    "img_base64": "/9j/4AAQ...",
    "top_n": 3
}

# return_img

also returns the images in base64 format in the result (not performant)

#llm

{
    "task" : "text",
    "prompt": "What color is the sky?",
    "max_length": 512,   #optional
    "temperature": 0.7   #optional
}

returns 

{
    "response": "The color of the sky...."
}

