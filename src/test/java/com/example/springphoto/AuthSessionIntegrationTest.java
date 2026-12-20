package com.example.springphoto;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.Cookie;
import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import com.fasterxml.jackson.core.type.TypeReference;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.test.web.servlet.MockMvc;

import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("local")
class AuthSessionIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Test
    void apiLoginKeepsUserAuthenticatedOnSubsequentRequests() throws Exception {
        String credentials = objectMapper.writeValueAsString(
                new Credentials("demo", "Demo12345!"));

        MvcResult login = mockMvc.perform(post("/api/auth/login")
                        .contentType("application/json")
                        .content(credentials))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.authenticated").value(true))
                .andExpect(jsonPath("$.username").value("demo"))
                .andReturn();

        Cookie sessionCookie = login.getResponse().getCookie("SESSION");
        org.junit.jupiter.api.Assertions.assertNotNull(sessionCookie, "login should return the Spring Session cookie");
        mockMvc.perform(get("/api/auth/status").cookie(sessionCookie))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.isLoggedIn").value(true))
                .andExpect(jsonPath("$.username").value("demo"));
    }

    @Test
    void registrationCreatesAccountAndRejectsDuplicateUsername() throws Exception {
        String username = "testuser" + UUID.randomUUID().toString().replace("-", "").substring(0, 8);
        String request = objectMapper.writeValueAsString(Map.of(
                "username", username,
                "email", username + "@example.test",
                "password", "TestPassword123!"));

        mockMvc.perform(post("/api/auth/register").contentType("application/json").content(request))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.registered").value(true))
                .andExpect(jsonPath("$.username").value(username));

        mockMvc.perform(post("/api/auth/register").contentType("application/json").content(request))
                .andExpect(status().isBadRequest());
    }

    @Test
    void partialConsumptionKeepsRemainderAndRejectsOverConsumption() throws Exception {
        Cookie session = loginDemo();
        String name = "tomatoes-" + UUID.randomUUID().toString().substring(0, 8);
        Long id = addFood(session, name, "3.000", "piece");

        mockMvc.perform(post("/api/foods/{id}/consume", id).cookie(session)
                        .contentType("application/json").content("{\"quantity\":1}"))
                .andExpect(status().isOk());
        assertFoodQuantity(session, name, "2.000");

        mockMvc.perform(post("/api/foods/{id}/consume", id).cookie(session)
                        .contentType("application/json").content("{\"quantity\":3}"))
                .andExpect(status().isBadRequest());
        assertFoodQuantity(session, name, "2.000");
    }

    @Test
    void partialWasteSavesHistoryAndPreservesCorrectUnitAndRemainder() throws Exception {
        Cookie session = loginDemo();
        String name = "milk-" + UUID.randomUUID().toString().substring(0, 8);
        Long id = addFood(session, name, "1.000", "l");

        mockMvc.perform(post("/api/foods/{id}/waste", id).cookie(session)
                        .contentType("application/json")
                        .content("{\"quantity\":0.400,\"reason\":\"spoiled\"}"))
                .andExpect(status().isOk());
        assertFoodQuantity(session, name, "0.600");

        MvcResult historyResponse = mockMvc.perform(get("/api/waste").cookie(session))
                .andExpect(status().isOk()).andReturn();
        List<Map<String, Object>> history = objectMapper.readValue(
                historyResponse.getResponse().getContentAsString(), new TypeReference<>() {});
        Map<String, Object> event = history.stream()
                .filter(row -> name.equals(row.get("foodName"))).findFirst().orElseThrow();
        assertEquals("l", event.get("unit"));
        assertEquals("spoiled", event.get("reason"));
        assertEquals(0, new BigDecimal(String.valueOf(event.get("quantity"))).compareTo(new BigDecimal("0.400")));

        mockMvc.perform(post("/api/foods/{id}/waste", id).cookie(session)
                        .contentType("application/json")
                        .content("{\"quantity\":1.000,\"reason\":\"over stock\"}"))
                .andExpect(status().isBadRequest());
        assertFoodQuantity(session, name, "0.600");
    }

    private Cookie loginDemo() throws Exception {
        String credentials = objectMapper.writeValueAsString(new Credentials("demo", "Demo12345!"));
        MvcResult login = mockMvc.perform(post("/api/auth/login")
                        .contentType("application/json").content(credentials))
                .andExpect(status().isOk()).andReturn();
        Cookie session = login.getResponse().getCookie("SESSION");
        assertNotNull(session);
        return session;
    }

    private Long addFood(Cookie session, String name, String quantity, String unit) throws Exception {
        Map<String, Object> food = Map.of(
                "name", name,
                "expiryDate", LocalDate.now().plusDays(14).toString(),
                "category", "test",
                "quantity", new BigDecimal(quantity),
                "unit", unit,
                "storageType", "fresh");
        mockMvc.perform(post("/api/foods").cookie(session).contentType("application/json")
                        .content(objectMapper.writeValueAsString(food)))
                .andExpect(status().isOk());
        return foodRows(session).stream().filter(row -> name.equals(row.get("name")))
                .map(row -> ((Number) row.get("id")).longValue()).findFirst().orElseThrow();
    }

    private void assertFoodQuantity(Cookie session, String name, String expected) throws Exception {
        Map<String, Object> food = foodRows(session).stream()
                .filter(row -> name.equals(row.get("name"))).findFirst().orElseThrow();
        assertEquals(0, new BigDecimal(String.valueOf(food.get("quantity")))
                .compareTo(new BigDecimal(expected)));
    }

    private List<Map<String, Object>> foodRows(Cookie session) throws Exception {
        MvcResult response = mockMvc.perform(get("/api/foods").cookie(session))
                .andExpect(status().isOk()).andReturn();
        return objectMapper.readValue(response.getResponse().getContentAsString(), new TypeReference<>() {});
    }

    private record Credentials(String username, String password) {}
}
