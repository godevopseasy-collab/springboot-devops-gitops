package com.example.devops;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;
@RestController
public class ApiController {
 @GetMapping("/") public String home() { return "Spring Boot DevOps demo is running! Try /api/hello or /actuator/health"; }
 @GetMapping("/api/hello") public Map<String,String> hello() { return Map.of("message","Hello from Spring Boot CI/CD GitOps!","status","ok"); }
}
