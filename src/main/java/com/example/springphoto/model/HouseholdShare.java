package com.example.springphoto.model;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;

@Entity
@Table(name="household_shares", uniqueConstraints=@UniqueConstraint(columnNames={"owner_id","member_id"}))
@Getter @Setter
public class HouseholdShare {
    @Id @GeneratedValue(strategy=GenerationType.IDENTITY)
    private Long id;
    @ManyToOne(fetch=FetchType.LAZY, optional=false) @JoinColumn(name="owner_id")
    private User owner;
    @ManyToOne(fetch=FetchType.LAZY, optional=false) @JoinColumn(name="member_id")
    private User member;
}
