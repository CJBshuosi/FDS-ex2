"""
    The CLS is that items can be added and be removed several
    times by any party without coordination, 
    yet all parties eventually agree on the final state.
"""

class CLS:
    def __init__(self):
        self.state = {}

    def add(self, item):
        """ If self.stat[item] is even, increment it to make it odd.
        If self.stat[item] is odd, do nothing.
        """
        if self.state.get(item, 0) % 2 == 0:
            self.state[item] = self.state.get(item, 0) + 1

    def remove(self, item):
        """ If self.stat[item] is odd, increment it to make it even.
        If self.stat[item] is even, do nothing.
        """
        if self.state.get(item, 0) % 2 == 1:
            self.state[item] = self.state.get(item, 0) + 1
    
    def mutual_sync(self, other):
        """ Merge two CLS states by taking the maximum count for each item.
        """
        for item, count in other.state.items():
            if item in self.state:
                self.state[item] = max(self.state[item], count)
            else:
                self.state[item] = count
    
    def contains(self, item):
        """ Check if the item is in the set (i.e., has an odd count).
        """
        return self.state.get(item, 0) % 2 == 1
    
if __name__ == "__main__":
    cls1 = CLS()
    cls2 = CLS()

    cls1.add('apple')
    cls1.add('banana')
    cls1.remove('apple')

    cls2.add('banana')
    cls2.add('cherry')
    cls2.remove('banana')

    print("Before sync:")
    print("CLS1:", cls1.state)
    print("CLS2:", cls2.state)

    cls1.mutual_sync(cls2)
    cls2.mutual_sync(cls1)

    print("After sync:")
    print("CLS1:\n", cls1.state)
    print("CLS2:\n", cls2.state)
    print("CLS1 contains 'apple':", cls1.contains('apple'))