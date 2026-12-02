---
id: spring-boot-basics
title: "Spring Boot Basics"
description: "Build a REST API with Spring Boot: project setup, controllers, dependency injection, validation, configuration and testing."
---

**Spring Boot** is the most widely used Java framework for building web services. It provides sensible defaults, an embedded server and dependency injection.

## Create a project

Generate a project at start.spring.io with **Spring Web**, **Validation** and **Spring Data JPA**, or use the template for your IDE. The entry point:

```java title=Application.java
@SpringBootApplication
public class Application {
    public static void main(String[] args) {
        SpringApplication.run(Application.class, args);
    }
}
```

## A REST controller

```java title=NoteController.java
import jakarta.validation.Valid;
import jakarta.validation.constraints.*;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import java.util.*;

record NoteRequest(@NotBlank @Size(max = 500) String text) {}
record Note(long id, String text) {}

@RestController
@RequestMapping("/api/notes")
class NoteController {

    private final NoteService service;

    NoteController(NoteService service) {      // constructor injection
        this.service = service;
    }

    @GetMapping
    List<Note> list() {
        return service.findAll();
    }

    @PostMapping
    ResponseEntity<Note> create(@Valid @RequestBody NoteRequest req) {
        Note created = service.create(req.text());
        return ResponseEntity.status(HttpStatus.CREATED).body(created);
    }

    @GetMapping("/{id}")
    Note get(@PathVariable long id) {
        return service.find(id).orElseThrow(
            () -> new ResponseStatusException(HttpStatus.NOT_FOUND));
    }
}
```

## Dependency injection

Spring creates and wires objects (**beans**) for you.

```java title=NoteService.java
import org.springframework.stereotype.Service;

@Service
class NoteService {
    private final NoteRepository repo;
    NoteService(NoteRepository repo) { this.repo = repo; }
    // business logic here
}
```

| Annotation | Role |
|---|---|
| `@RestController`, `@Controller` | Web layer |
| `@Service` | Business logic |
| `@Repository` | Data access |
| `@Configuration`, `@Bean` | Explicit bean definitions |
| `@Value`, `@ConfigurationProperties` | Read configuration |

## Configuration

```yaml title=application.yml
server:
  port: 8080
spring:
  datasource:
    url: ${DATABASE_URL}
    username: ${DB_USER}
    password: ${DB_PASSWORD}
  jpa:
    hibernate:
      ddl-auto: validate
```

Keep secrets in environment variables, never in the repository.

## Testing

```java title=NoteControllerTest.java
@WebMvcTest(NoteController.class)
class NoteControllerTest {
    @Autowired MockMvc mvc;
    @MockBean NoteService service;

    @Test
    void rejectsBlankText() throws Exception {
        mvc.perform(post("/api/notes")
                .contentType("application/json")
                .content("{\"text\":\"\"}"))
           .andExpect(status().isBadRequest());
    }
}
```

## Production readiness

- Add `spring-boot-starter-actuator` for `/actuator/health` and metrics.
- Handle errors with `@ControllerAdvice`.
- Secure endpoints with Spring Security; hash passwords with bcrypt.
- See [Authentication and web security](/docs/web-dev/authentication-and-security) for concepts.
