---
id: junit-and-build-tools
title: "Testing with JUnit and Build Tools (Maven and Gradle)"
description: "Build and test Java projects: Maven and Gradle basics, JUnit 5 tests, assertions, parameterised tests and mocking with Mockito."
---

## Build tools

| Tool | Config file | Notes |
|---|---|---|
| Maven | `pom.xml` | Convention over configuration; huge ecosystem |
| Gradle | `build.gradle(.kts)` | Flexible, fast incremental builds |

```xml title=pom.xml
<project>
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.prepverse</groupId>
  <artifactId>notes</artifactId>
  <version>1.0.0</version>

  <properties>
    <maven.compiler.release>21</maven.compiler.release>
  </properties>

  <dependencies>
    <dependency>
      <groupId>org.junit.jupiter</groupId>
      <artifactId>junit-jupiter</artifactId>
      <version>5.10.2</version>
      <scope>test</scope>
    </dependency>
  </dependencies>
</project>
```

```bash
mvn clean test       # compile and run tests
mvn package          # build the jar
```

Standard layout: `src/main/java`, `src/main/resources`, `src/test/java`.

## JUnit 5 tests

```java title=CartTest.java
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class CartTest {
    private Cart cart;

    @BeforeEach
    void setUp() { cart = new Cart(); }

    @Test
    void emptyCartHasZeroTotal() {
        assertEquals(0.0, cart.total(), 0.0001);
    }

    @Test
    void addsItemPrices() {
        cart.add(new Item("pen", 10));
        cart.add(new Item("book", 25));
        assertEquals(35.0, cart.total(), 0.0001);
    }

    @Test
    void rejectsNegativePrice() {
        assertThrows(IllegalArgumentException.class, () -> new Item("x", -1));
    }
}
```

## Parameterised tests

```java title=ParamTest.java
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;

class MathTest {
    @ParameterizedTest
    @CsvSource({"1,2,3", "0,0,0", "-5,5,0"})
    void adds(int a, int b, int expected) {
        assertEquals(expected, a + b);
    }
}
```

## Mocking with Mockito

```java title=ServiceTest.java
import static org.mockito.Mockito.*;

class OrderServiceTest {
    @Test
    void chargesThePaymentGateway() {
        PaymentGateway gateway = mock(PaymentGateway.class);
        when(gateway.charge(anyDouble())).thenReturn(true);

        OrderService service = new OrderService(gateway);
        assertTrue(service.checkout(49.99));

        verify(gateway).charge(49.99);
    }
}
```

## Testing guidelines

- Test behaviour, not implementation details; keep tests fast and independent.
- Name tests by the scenario and expected outcome.
- Mock only **boundaries** (network, database, clock), not your own simple classes.
- Run tests in CI on every push (see [Testing and deployment](/docs/web-dev/testing-and-deployment)).
