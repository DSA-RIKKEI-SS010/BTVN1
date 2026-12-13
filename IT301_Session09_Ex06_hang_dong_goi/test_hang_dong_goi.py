try:
    import pytest
except ImportError:  # Fallback when running without pytest installed
    class _DummyPytest:
        @staticmethod
        def raises(exc_type, match=None):
            @contextlib.contextmanager
            def _ctx():
                try:
                    yield
                except exc_type as e:
                    if match is not None:
                        import re
                        assert re.search(match, str(e)), f"Expected match {match!r} in {str(e)!r}"
                    return
                raise AssertionError(f"Expected {exc_type.__name__} to be raised")
            return _ctx()
    import contextlib
    pytest = _DummyPytest()

from hang_dong_goi import PackingQueue


def test_single_order():
    q = PackingQueue()
    q.enqueue("TK01")
    assert q.size() == 1
    assert q.peek() == "TK01"
    assert q.dequeue() == "TK01"
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None


def test_drain_then_enqueue_again():
    q = PackingQueue()
    for code in ("TK101", "TK102", "TK103"):
        q.enqueue(code)
    assert q.peek() == "TK101"
    assert q.size() == 3

    assert q.dequeue() == "TK101"
    assert q.dequeue() == "TK102"
    assert q.dequeue() == "TK103"
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None

    q.enqueue("TK104")
    q.enqueue("TK105")
    assert q.size() == 2
    assert q.peek() == "TK104"
    assert q.dequeue() == "TK104"
    assert q.dequeue() == "TK105"
    assert q.size() == 0
    assert q.head is None
    assert q.tail is None


def test_peek_when_empty():
    q = PackingQueue()
    with pytest.raises(IndexError, match="hàng đợi rỗng"):
        q.peek()

    q.enqueue("TK200")
    q.dequeue()
    with pytest.raises(IndexError, match="hàng đợi rỗng"):
        q.peek()


def test_interleaved_enqueue_dequeue():
    q = PackingQueue()
    q.enqueue("A")
    q.enqueue("B")
    assert q.dequeue() == "A"
    assert q.peek() == "B"
    q.enqueue("C")
    assert q.size() == 2
    assert q.dequeue() == "B"
    assert q.dequeue() == "C"
    assert q.size() == 0
    assert q.tail is None


if __name__ == "__main__":
    test_single_order()
    test_drain_then_enqueue_again()
    test_peek_when_empty()
    test_interleaved_enqueue_dequeue()
    print("All 4 tests passed!")
