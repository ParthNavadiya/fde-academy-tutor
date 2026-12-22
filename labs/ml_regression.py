"""Module 2: standard-library batch gradient descent, no paid APIs."""
def train(xs, ys, lr=.01, epochs=2000):
    if len(xs) != len(ys) or not xs:
        raise ValueError("Equal, nonempty training arrays required")
    w = b = 0.0
    for _ in range(epochs):
        errors = [w*x+b-y for x,y in zip(xs, ys)]
        dw = sum(2*e*x for e,x in zip(errors, xs)) / len(xs)
        db = sum(2*e for e in errors) / len(xs)
        w -= lr * dw
        b -= lr * db
    mse = sum((w*x+b-y)**2 for x,y in zip(xs,ys))/len(xs)
    return w,b,mse

if __name__ == "__main__":
    w,b,loss = train([1,2,3,4,5],[30,40,50,60,70])
    print(f"Weight {w:.2f}, bias {b:.2f}, MSE {loss:.4f}")
    print(f"6 km prediction: Rs {w*6+b:.2f}")
    assert abs(w*6+b-80)<.1
