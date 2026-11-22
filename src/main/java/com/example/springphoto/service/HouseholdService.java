package com.example.springphoto.service;

import java.util.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import com.example.springphoto.model.HouseholdShare;
import com.example.springphoto.model.User;
import com.example.springphoto.repository.HouseholdShareRepository;
import com.example.springphoto.repository.UserRepository;
import lombok.RequiredArgsConstructor;

@Service @RequiredArgsConstructor
public class HouseholdService {
    private final HouseholdShareRepository shares;
    private final UserRepository users;
    @Transactional(readOnly=true) public List<Integer> accessibleUserIds(User user) {
        Set<Integer> ids = new LinkedHashSet<>(); ids.add(user.getId());
        for (HouseholdShare share : shares.findByOwnerOrMember(user, user)) { ids.add(share.getOwner().getId()); ids.add(share.getMember().getId()); }
        return List.copyOf(ids);
    }
    public boolean canAccess(User owner, User actor) { return owner != null && actor != null && accessibleUserIds(actor).contains(owner.getId()); }
    @Transactional(readOnly=true) public List<Map<String,Object>> members(User user) {
        return shares.findByOwner(user).stream().map(s -> Map.<String,Object>of("username",s.getMember().getUsername(),"email",s.getMember().getEmail())).toList();
    }
    @Transactional public void share(String email, User owner) {
        if (email == null || email.isBlank()) throw new IllegalArgumentException("Enter an account email address.");
        User member = users.findByEmail(email.trim().toLowerCase(Locale.ROOT)).orElseThrow(() -> new IllegalArgumentException("No registered account uses that email address."));
        if (member.getId().equals(owner.getId())) throw new IllegalArgumentException("You cannot share your fridge with yourself.");
        if (shares.findByOwnerAndMember(owner,member).isPresent()) throw new IllegalArgumentException("This account already has access.");
        HouseholdShare share = new HouseholdShare(); share.setOwner(owner); share.setMember(member); shares.save(share);
    }
    @Transactional public void revoke(String email, User owner) {
        User member = users.findByEmail(email.trim().toLowerCase(Locale.ROOT)).orElseThrow(() -> new IllegalArgumentException("Account not found.")); shares.deleteByOwnerAndMember(owner,member);
    }
}
