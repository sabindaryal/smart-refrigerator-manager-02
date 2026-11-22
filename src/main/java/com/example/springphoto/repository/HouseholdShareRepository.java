package com.example.springphoto.repository;

import java.util.List;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;
import com.example.springphoto.model.HouseholdShare;
import com.example.springphoto.model.User;

public interface HouseholdShareRepository extends JpaRepository<HouseholdShare, Long> {
    List<HouseholdShare> findByOwnerOrMember(User owner, User member);
    List<HouseholdShare> findByOwner(User owner);
    Optional<HouseholdShare> findByOwnerAndMember(User owner, User member);
    void deleteByOwnerAndMember(User owner, User member);
}
