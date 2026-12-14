from client_stub import add, subtract, multiply, divide
import httpx


def main():
    try:
        print("Addition:", add(10, 20))
        print("Subtraction:", subtract(10, 20))
        print("Multiplication:", multiply(10, 20))
        print("Division:", divide(10, 2))

        print("Division by zero:", divide(10, 0))

    except ValueError as e:
        print("Remote procedure error:", e)

    except httpx.ConnectError:
        print("Unable to connect to the server.")

    except httpx.TimeoutException:
        print("Server response timed out.")

    except httpx.HTTPStatusError as e:
        print("HTTP error:", e.response.status_code)


if __name__ == "__main__":
    main()