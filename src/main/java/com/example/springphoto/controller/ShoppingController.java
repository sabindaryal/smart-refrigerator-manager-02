package com.example.springphoto.controller;

import java.math.BigDecimal;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;
import com.example.springphoto.model.User;
import com.example.springphoto.security.CustomUserDetails;
import com.example.springphoto.service.ShoppingListService;
import lombok.RequiredArgsConstructor;

@RestController @RequestMapping("/api/shopping-list") @RequiredArgsConstructor
public class ShoppingController {
    private final ShoppingListService service;
    private User current(CustomUserDetails p) { if(p==null||p.getUser()==null) throw new ResponseStatusException(HttpStatus.UNAUTHORIZED); return p.getUser(); }
    @GetMapping public Object list(@AuthenticationPrincipal CustomUserDetails p) { return service.list(current(p)); }
    @PostMapping public Object add(@RequestBody ShoppingRequest request,@AuthenticationPrincipal CustomUserDetails p) {
        try { return service.add(request.name(),request.quantity(),request.unit(),current(p)); }
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.BAD_REQUEST,e.getMessage());}
    }
    @PatchMapping("/{id}") public Object update(@PathVariable Long id,@RequestBody ShoppingUpdate request,@AuthenticationPrincipal CustomUserDetails p) {
        try{return service.toggle(id,request.purchased(),current(p));}
        catch(SecurityException e){throw new ResponseStatusException(HttpStatus.FORBIDDEN,e.getMessage());}
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND,e.getMessage());}
    }
    @DeleteMapping("/{id}") public void delete(@PathVariable Long id,@AuthenticationPrincipal CustomUserDetails p) {
        try{service.delete(id,current(p));}
        catch(SecurityException e){throw new ResponseStatusException(HttpStatus.FORBIDDEN,e.getMessage());}
        catch(IllegalArgumentException e){throw new ResponseStatusException(HttpStatus.NOT_FOUND,e.getMessage());}
    }
    public record ShoppingRequest(String name, BigDecimal quantity, String unit) {}
    public record ShoppingUpdate(boolean purchased) {}
}
