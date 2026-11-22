package com.example.springphoto.controller;

import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import com.example.springphoto.model.User;
import com.example.springphoto.security.CustomUserDetails;
import com.example.springphoto.service.HouseholdService;
import lombok.RequiredArgsConstructor;

@RestController @RequestMapping("/api/household/members") @RequiredArgsConstructor
public class HouseholdController {
    private final HouseholdService service;
    private User current(CustomUserDetails p) { if(p==null||p.getUser()==null) throw new ResponseStatusException(HttpStatus.UNAUTHORIZED); return p.getUser(); }
    @GetMapping public Object members(@AuthenticationPrincipal CustomUserDetails p) { return service.members(current(p)); }
    @PostMapping public Object share(@RequestBody ShareRequest request,@AuthenticationPrincipal CustomUserDetails p) {
        try{service.share(request.email(),current(p));return service.members(current(p));}
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,e.getMessage());}
    }
    @DeleteMapping public Object revoke(@RequestBody ShareRequest request,@AuthenticationPrincipal CustomUserDetails p) {
        try{service.revoke(request.email(),current(p));return service.members(current(p));}
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND,e.getMessage());}
    }
    public record ShareRequest(String email) {}
}
