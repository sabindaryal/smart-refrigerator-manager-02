package com.example.springphoto.controller;

import java.util.LinkedHashMap;
import java.util.Map;
import java.math.BigDecimal;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import com.example.springphoto.model.User;
import com.example.springphoto.security.CustomUserDetails;
import com.example.springphoto.service.MenuSuggestionService;
import com.example.springphoto.service.UserService;
import com.example.springphoto.service.WasteService;
import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/api")
@RequiredArgsConstructor
public class FeatureController {
    private final WasteService wasteService;
    private final MenuSuggestionService menuService;
    private final UserService userService;

    private User current(CustomUserDetails principal) {
        if (principal == null || principal.getUser() == null) throw new ResponseStatusException(HttpStatus.UNAUTHORIZED);
        return principal.getUser();
    }
    @GetMapping("/waste") public Object history(@AuthenticationPrincipal CustomUserDetails principal) { return wasteService.history(current(principal)); }
    @PostMapping("/foods/{id}/waste") public Object waste(@PathVariable Long id, @RequestBody(required=false) WasteRequest request, @AuthenticationPrincipal CustomUserDetails principal) {
        try { return wasteService.recordWaste(id, request == null ? null : request.quantity(), request == null ? null : request.reason(), current(principal)); }
        catch (SecurityException e) { throw new ResponseStatusException(HttpStatus.FORBIDDEN, e.getMessage()); }
        catch (IllegalArgumentException e) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST, e.getMessage()); }
    }
    @GetMapping("/menu-suggestions") public Object suggestions(@AuthenticationPrincipal CustomUserDetails principal) { return menuService.suggest(current(principal)); }
    @GetMapping("/profile") public Object profile(@AuthenticationPrincipal CustomUserDetails principal) {
        User u = current(principal); Map<String,Object> result = new LinkedHashMap<>(); result.put("username", u.getUsername()); result.put("email", u.getEmail());
        result.put("displayName", u.getDisplayName()); result.put("preferredLanguage", u.getPreferredLanguage()); result.put("expiryReminderDays", u.getExpiryReminderDays()); result.put("dietaryPreference", u.getDietaryPreference()); result.put("allergies", u.getAllergies()); result.put("servings", u.getServings()); result.put("maxCookingMinutes", u.getMaxCookingMinutes()); return result;
    }
    @PatchMapping("/profile") public Object updateProfile(@RequestBody ProfileRequest request, @AuthenticationPrincipal CustomUserDetails principal) {
        try { User u = userService.updateProfile(current(principal), request.displayName(), request.preferredLanguage()); return profileFrom(u); }
        catch (IllegalArgumentException e) { throw new ResponseStatusException(HttpStatus.BAD_REQUEST, e.getMessage()); }
    }
    @PatchMapping("/profile/preferences") public Object updatePreferences(@RequestBody PreferencesRequest request, @AuthenticationPrincipal CustomUserDetails principal) {
        User u = current(principal);
        if (request.expiryReminderDays() < 0 || request.expiryReminderDays() > 30 || request.servings() < 1 || request.servings() > 20 || request.maxCookingMinutes() < 5 || request.maxCookingMinutes() > 240 || (request.dietaryPreference() != null && request.dietaryPreference().length() > 80) || (request.allergies() != null && request.allergies().length() > 240)) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Check reminder and recipe preference values.");
        u.setExpiryReminderDays(request.expiryReminderDays()); u.setDietaryPreference(request.dietaryPreference() == null ? "" : request.dietaryPreference().trim()); u.setAllergies(request.allergies() == null ? "" : request.allergies().trim()); u.setServings(request.servings()); u.setMaxCookingMinutes(request.maxCookingMinutes());
        userService.savePreferences(u); return profileFrom(u);
    }
    private Object profileFrom(User u) { Map<String,Object> result=new LinkedHashMap<>(); result.put("username",u.getUsername());result.put("email",u.getEmail());result.put("displayName",u.getDisplayName());result.put("preferredLanguage",u.getPreferredLanguage()); result.put("expiryReminderDays",u.getExpiryReminderDays()); result.put("dietaryPreference",u.getDietaryPreference()); result.put("allergies",u.getAllergies()); result.put("servings",u.getServings()); result.put("maxCookingMinutes",u.getMaxCookingMinutes()); return result; }
    public record WasteRequest(BigDecimal quantity, String reason) {}
    public record ProfileRequest(String displayName, String preferredLanguage) {}
    public record PreferencesRequest(int expiryReminderDays, String dietaryPreference, String allergies, int servings, int maxCookingMinutes) {}
}
