mary_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - mary_interact

mary_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Mary]<white> Hello... I'm waiting for news about my husband Bob. He suffered a burn injury."

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Mary]<white> <context.message>"
                    - define payload <map[pnj=mary;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Mary]<white> <[data].get[reponse]>"


haroldSon_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - haroldSon_interact

haroldSon_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Harold's son]<white> Hey, I'm waiting for news about my grandpa. I don't know what happened or why I'm here yet."

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Harold's son - Arthur]<white> <context.message>"
                    - define payload <map[pnj=arthur;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Harold's son - Arthur]<white> <[data].get[reponse]>"


JohnMom_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - JohnMom_interact

JohnMom_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[John's mother - Sandra]<white> I'm waiting for news about my son."

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> John's mother - Sandra]<white> <context.message>"
                    - define payload <map[pnj=sandra;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[John's mother - Sandra]<white> <[data].get[reponse]>"


AliceManager_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - AliceManager_interact

AliceManager_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Alice's manager - Henry]<white> Good afternoon, I'm Alice's manager."

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Alice's manager - Henry]<white> <context.message>"
                    - define payload <map[pnj=henry;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Alice's manager - Henry]<white> <[data].get[reponse]>"


MariaSecretary_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - MariaSecretary_interact

MariaSecretary_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Secretary - Maria]<white> Hi, I'm Maria"

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Secretary - Maria]<white> <context.message>"
                    - define payload <map[pnj=maria;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Secretary - Maria]<white> <[data].get[reponse]>"


TimSecretary_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - TimSecretary_interact

TimSecretary_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Secretary - Tim]<white> Hi, I'm Tim"

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Secretary - Tim]<white> <context.message>"
                    - define payload <map[pnj=tim;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Secretary - Tim]<white> <[data].get[reponse]>"





NoemiDoctor_assignment:
    type: assignment
    actions:
        on assignment:
        - trigger name:click state:true
        - trigger name:chat state:true radius:5
    interact scripts:
    - NoemiDoctor_interact

NoemiDoctor_interact:
    type: interact
    steps:
        1:
            click trigger:
                script:
                - narrate "<gold>[Doctor - Noemi]<white> I'm quite sick"

            chat trigger:
                1:
                    trigger: /*/
                    hide trigger message: true
                    script:
                    - narrate "<gray>[You -> Doctor - Noemi]<white> <context.message>"
                    - define payload <map[pnj=noemi;player=<player.name>;message=<context.message>].to_json>
                    - ~webget http://127.0.0.1:5000/discussion data:<[payload]> headers:<map[Content-Type=application/json]> save:res
                    - if <entry[res].failed>:
                        - narrate "<red>[Error] Unable to connect to the local AI."
                        - stop
                    - define data <util.parse_yaml[<entry[res].result>]>
                    - narrate "<gold>[Doctor - Noemi]<white> <[data].get[reponse]>"