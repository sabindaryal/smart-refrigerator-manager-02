package com.example.springphoto.controller;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;
import com.example.springphoto.model.User;
import com.example.springphoto.security.CustomUserDetails;
import com.example.springphoto.service.FoodService;
import com.example.springphoto.service.WasteService;
import lombok.RequiredArgsConstructor;

@RestController @RequestMapping("/api") @RequiredArgsConstructor
public class DashboardController {
    private final FoodService foodService;
    private final WasteService wasteService;
    private User current(CustomUserDetails p) { if(p==null||p.getUser()==null) throw new ResponseStatusException(HttpStatus.UNAUTHORIZED); return p.getUser(); }
    @GetMapping("/expiry-alerts") public Object expiryAlerts(@AuthenticationPrincipal CustomUserDetails p) {
        User user=current(p); int days=user.getExpiryReminderDays()==null?3:user.getExpiryReminderDays(); LocalDate cutoff=LocalDate.now().plusDays(days);
        return foodService.getAllFoods(user).stream().filter(f->f.getExpiryDate()!=null&&!f.getExpiryDate().isAfter(cutoff)).toList();
    }
    @GetMapping("/waste/insights") public Object wasteInsights(@AuthenticationPrincipal CustomUserDetails p) {
        var rows=wasteService.history(current(p)); Map<String,Object> result=new LinkedHashMap<>();
        result.put("eventCount",rows.size()); result.put("totalQuantity",rows.stream().map(e->e.getQuantity()==null?BigDecimal.ZERO:e.getQuantity()).reduce(BigDecimal.ZERO,BigDecimal::add));
        result.put("byCategory",rows.stream().collect(java.util.stream.Collectors.groupingBy(e->e.getCategory()==null?"Other":e.getCategory(),java.util.stream.Collectors.summingInt(e->1))));
        result.put("byReason",rows.stream().collect(java.util.stream.Collectors.groupingBy(e->e.getReason()==null?"Other":e.getReason(),java.util.stream.Collectors.summingInt(e->1)))); return result;
    }
}
